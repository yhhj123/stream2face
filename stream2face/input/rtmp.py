"""RTMP/SRT stream input source using FFmpeg subprocess."""

from __future__ import annotations

import logging
import shutil
import subprocess
import threading

import numpy as np

from stream2face.input.base import InputSource

logger = logging.getLogger(__name__)


class RTMPSource(InputSource):
    """Read video frames from an RTMP/SRT stream using FFmpeg."""

    def __init__(self, url: str, width: int = 1280, height: int = 720, fps: int = 30):
        self._url = url
        self._width = width
        self._height = height
        self._fps = fps
        self._process: subprocess.Popen | None = None
        self._frame_size = width * height * 3  # BGR24

    def open(self) -> None:
        if not self._url:
            raise ValueError("RTMP URL is empty")

        # Find ffmpeg executable
        ffmpeg_path = shutil.which("ffmpeg")
        if not ffmpeg_path:
            raise FileNotFoundError("ffmpeg not found in PATH. Please install FFmpeg.")

        cmd = [
            ffmpeg_path,
            "-loglevel", "error",
            "-i", self._url,
            "-f", "rawvideo",
            "-pix_fmt", "bgr24",
            "-s", f"{self._width}x{self._height}",
            "-r", str(self._fps),
            "-an",  # No audio (handled separately)
            "pipe:1",
        ]

        self._process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=self._frame_size * 2,
        )
        logger.info("RTMP source opened: %s (%dx%d)", self._url, self._width, self._height)

    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        if self._process is None or self._process.poll() is not None:
            return False, None

        try:
            raw = self._process.stdout.read(self._frame_size)
            if len(raw) != self._frame_size:
                return False, None

            frame = np.frombuffer(raw, dtype=np.uint8).reshape(
                (self._height, self._width, 3)
            )
            return True, frame
        except Exception as e:
            logger.error("RTMP read error: %s", e)
            return False, None

    def close(self) -> None:
        if self._process is not None:
            self._process.terminate()
            try:
                self._process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._process.kill()
            self._process = None
            logger.info("RTMP source closed: %s", self._url)

    def get_fps(self) -> float:
        return float(self._fps)

    def get_resolution(self) -> tuple[int, int]:
        return self._width, self._height

    @property
    def is_open(self) -> bool:
        return self._process is not None and self._process.poll() is None
