"""Pipeline orchestrator - coordinates all processing threads."""

from __future__ import annotations

import logging
import threading
import time
from typing import TYPE_CHECKING

from stream2face.config import AppConfig
from stream2face.face.pipeline import FaceSwapPipeline
from stream2face.input.base import InputSource
from stream2face.input.file import FileSource
from stream2face.input.webcam import WebcamSource
from stream2face.output.base import OutputSink
from stream2face.output.preview import PreviewOutput
from stream2face.output.virtual_camera import VirtualCameraOutput
from stream2face.utils.frame_buffer import ThreadSafeFrameBuffer
from stream2face.utils.gpu import log_gpu_status
from stream2face.utils.timer import FPSCounter

logger = logging.getLogger(__name__)


class PipelineOrchestrator:
    """Central coordinator that owns all threads, buffers, and components.

    Manages the lifecycle of:
    - Video capture thread
    - Face processing thread
    - Video output thread
    - Voice processing thread (when enabled)
    """

    def __init__(self, config: AppConfig):
        self._config = config
        self._running = threading.Event()

        # Buffers
        self._raw_frame_buf = ThreadSafeFrameBuffer(maxsize=config.performance.max_buffer_size)
        self._processed_frame_buf = ThreadSafeFrameBuffer(maxsize=config.performance.max_buffer_size)

        # Components
        self._input_source: InputSource | None = None
        self._face_pipeline: FaceSwapPipeline | None = None
        self._voice_pipeline = None
        self._output_sinks: list[OutputSink] = []
        self._preview = PreviewOutput()
        self._fps_counter = FPSCounter()

        # Threads
        self._threads: list[threading.Thread] = []

        # Status
        self._status = "stopped"
        self._error: str | None = None

    @property
    def status(self) -> str:
        return self._status

    @property
    def error(self) -> str | None:
        return self._error

    @property
    def fps(self) -> float:
        return self._fps_counter.fps

    @property
    def preview(self) -> PreviewOutput:
        return self._preview

    @property
    def is_running(self) -> bool:
        return self._running.is_set()

    def initialize(self) -> None:
        """Load models and prepare components. Call once at startup."""
        log_gpu_status()

        if self._config.face_swap.enabled:
            self._face_pipeline = FaceSwapPipeline(self._config)
            self._face_pipeline.load()
            if self._config.face_swap.target_face_image:
                self._face_pipeline.set_target_face(self._config.face_swap.target_face_image)

        if self._config.voice.enabled:
            from stream2face.voice.pipeline import VoiceConversionPipeline
            self._voice_pipeline = VoiceConversionPipeline(self._config)
            if self._config.voice.rvc_model_path:
                self._voice_pipeline.load_model(
                    self._config.voice.rvc_model_path,
                    self._config.voice.rvc_index_path,
                )

        self._status = "initialized"
        logger.info("Orchestrator initialized")

    def start(self) -> None:
        """Start all processing threads."""
        if self._running.is_set():
            logger.warning("Pipeline already running")
            return

        self._error = None

        # Create input source
        self._input_source = self._create_input_source()
        try:
            self._input_source.open()
        except Exception as e:
            self._error = f"Failed to open input: {e}"
            self._status = "error"
            logger.error(self._error)
            return

        # Create output sinks
        self._output_sinks = self._create_output_sinks()
        w, h = self._input_source.get_resolution()
        out_w = self._config.output.width or w
        out_h = self._config.output.height or h
        out_fps = self._config.output.fps or self._input_source.get_fps()

        for sink in self._output_sinks:
            try:
                sink.open(out_w, out_h, out_fps)
            except Exception as e:
                logger.error("Failed to open output sink: %s", e)

        # Start threads
        self._running.set()
        self._threads = [
            threading.Thread(target=self._capture_loop, name="video-capture", daemon=True),
            threading.Thread(target=self._face_process_loop, name="face-process", daemon=True),
            threading.Thread(target=self._output_loop, name="video-output", daemon=True),
        ]

        # Voice processing thread
        if self._voice_pipeline and self._voice_pipeline.ready:
            self._threads.append(
                threading.Thread(target=self._voice_process_loop, name="voice-process", daemon=True)
            )

        for t in self._threads:
            t.start()

        self._status = "running"
        logger.info("Pipeline started with %d threads", len(self._threads))

    def stop(self) -> None:
        """Stop all threads and cleanup."""
        if not self._running.is_set():
            return

        logger.info("Stopping pipeline...")
        self._running.clear()

        for t in self._threads:
            t.join(timeout=5.0)
            if t.is_alive():
                logger.warning("Thread %s did not stop in time", t.name)

        self._threads.clear()

        if self._voice_pipeline:
            self._voice_pipeline.stop()

        if self._input_source:
            self._input_source.close()
            self._input_source = None

        for sink in self._output_sinks:
            try:
                sink.close()
            except Exception as e:
                logger.error("Error closing output sink: %s", e)
        self._output_sinks.clear()

        self._raw_frame_buf.clear()
        self._processed_frame_buf.clear()

        self._status = "stopped"
        logger.info("Pipeline stopped")

    def update_target_face(self, image_path: str) -> bool:
        """Dynamically update the target face for swapping."""
        if self._face_pipeline is None:
            return False
        return self._face_pipeline.set_target_face(image_path)

    def update_voice_model(self, model_path: str, index_path: str = "") -> bool:
        """Dynamically load a new voice model."""
        if self._voice_pipeline is None:
            from stream2face.voice.pipeline import VoiceConversionPipeline
            self._voice_pipeline = VoiceConversionPipeline(self._config)
        return self._voice_pipeline.load_model(model_path, index_path)

    def update_config(self, **kwargs) -> None:
        """Update configuration values dynamically."""
        for key, value in kwargs.items():
            parts = key.split(".")
            obj = self._config
            for part in parts[:-1]:
                obj = getattr(obj, part)
            setattr(obj, parts[-1], value)

    # --- Thread targets ---

    def _capture_loop(self) -> None:
        """T1: Read frames from input source into raw buffer."""
        while self._running.is_set():
            try:
                ok, frame = self._input_source.read_frame()
                if not ok or frame is None:
                    time.sleep(0.001)
                    continue
                self._raw_frame_buf.put(frame)
            except Exception as e:
                logger.error("Capture error: %s", e)
                time.sleep(0.01)

    def _face_process_loop(self) -> None:
        """T2: Pull frames, run face swap, push to processed buffer."""
        while self._running.is_set():
            frame = self._raw_frame_buf.get(timeout=0.05)
            if frame is None:
                continue
            try:
                if self._face_pipeline and self._face_pipeline.ready:
                    frame = self._face_pipeline.process_frame(frame)
                self._processed_frame_buf.put(frame)
                self._preview.update(frame)
                self._fps_counter.tick()
            except Exception as e:
                logger.error("Face processing error: %s", e)
                # Pass through unprocessed frame on error
                self._processed_frame_buf.put(frame)
                self._preview.update(frame)

    def _output_loop(self) -> None:
        """T3: Pull processed frames and send to output sinks."""
        while self._running.is_set():
            frame = self._processed_frame_buf.get(timeout=0.05)
            if frame is None:
                continue
            for sink in self._output_sinks:
                try:
                    sink.write_frame(frame)
                except Exception as e:
                    logger.error("Output error: %s", e)

    def _voice_process_loop(self) -> None:
        """T4+T5: Audio capture, voice conversion, and playback."""
        self._voice_pipeline.start()
        self._voice_pipeline.process_loop()

    # --- Factory methods ---

    def _create_input_source(self) -> InputSource:
        cfg = self._config.input
        if cfg.type == "webcam":
            return WebcamSource(
                index=cfg.webcam_index,
                width=cfg.width,
                height=cfg.height,
                fps=cfg.fps,
            )
        elif cfg.type == "file":
            return FileSource(file_path=cfg.file_path)
        elif cfg.type == "rtmp":
            from stream2face.input.rtmp import RTMPSource
            return RTMPSource(url=cfg.rtmp_url, width=cfg.width, height=cfg.height)
        else:
            raise ValueError(f"Unknown input type: {cfg.type}")

    def _create_output_sinks(self) -> list[OutputSink]:
        sinks = []
        if self._config.output.virtual_camera:
            try:
                sinks.append(VirtualCameraOutput())
            except Exception as e:
                logger.error("Failed to create virtual camera: %s", e)

        if self._config.output.rtmp_url:
            try:
                from stream2face.output.rtmp_output import RTMPOutput
                sinks.append(RTMPOutput(self._config.output.rtmp_url))
            except ImportError:
                logger.warning("RTMP output not yet implemented")

        return sinks
