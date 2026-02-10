"""Voice conversion pipeline: capture → convert → playback."""

from __future__ import annotations

import logging
import threading
import time

from stream2face.config import AppConfig
from stream2face.voice.audio_io import AudioCapture, AudioPlayback
from stream2face.voice.rvc_engine import RVCEngine

logger = logging.getLogger(__name__)


class VoiceConversionPipeline:
    """Real-time voice conversion pipeline.

    Captures audio from microphone, converts using RVC,
    and plays back through speakers.
    """

    def __init__(self, config: AppConfig):
        self._config = config
        self._engine = RVCEngine(gpu_id=config.performance.gpu_id)
        self._capture = AudioCapture(chunk_duration_ms=config.performance.audio_chunk_ms)
        self._playback = AudioPlayback(chunk_duration_ms=config.performance.audio_chunk_ms)
        self._running = threading.Event()

    def load_model(self, model_path: str, index_path: str = "") -> bool:
        """Load an RVC voice model."""
        return self._engine.load_model(
            model_path=model_path,
            index_path=index_path,
            f0_method=self._config.voice.f0_method,
            f0_up_key=self._config.voice.f0_up_key,
            index_rate=self._config.voice.index_rate,
        )

    @property
    def ready(self) -> bool:
        return self._engine.loaded

    def start(self) -> None:
        """Start audio capture and playback streams."""
        self._capture.start()
        self._playback.start()
        self._running.set()
        logger.info("Voice conversion pipeline started")

    def stop(self) -> None:
        """Stop audio streams."""
        self._running.clear()
        self._capture.stop()
        self._playback.stop()
        logger.info("Voice conversion pipeline stopped")

    def process_loop(self) -> None:
        """Main processing loop. Run in a dedicated thread.

        Continuously reads audio chunks, converts them, and outputs.
        """
        while self._running.is_set():
            chunk = self._capture.read_chunk()
            if chunk is None:
                time.sleep(0.005)
                continue

            if self._engine.loaded:
                converted = self._engine.convert_chunk(
                    chunk, sample_rate=self._capture.sample_rate
                )
                self._playback.write_chunk(converted)
            else:
                # Pass through when no model loaded
                self._playback.write_chunk(chunk)
