"""RTMP stream output using FFmpeg subprocess."""

from __future__ import annotations

import logging
import shutil
import subprocess

import numpy as np

from stream2face.output.base import OutputSink

logger = logging.getLogger(__name__)


class RTMPOutput(OutputSink):
    """Push processed video frames to an RTMP server using FFmpeg."""

    def __init__(self, rtmp_url: str):
        self._url = rtmp_url
        self._process: subprocess.Popen | None = None
        self._width = 0
        self._height = 0

    def open(self, width: int, height: int, fps: float) -> None:
        if not self._url:
            raise ValueError("RTMP output URL is empty")

        self._width = width
        self._height = height

        # Find ffmpeg executable
        ffmpeg_path = shutil.which("ffmpeg")
        if not ffmpeg_path:
            raise FileNotFoundError("ffmpeg not found in PATH. Please install FFmpeg.")

        cmd = [
            ffmpeg_path,
            "-y",
            "-loglevel", "error",
            # Input: raw video from pipe
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-pix_fmt", "bgr24",
            "-s", f"{width}x{height}",
            "-r", str(int(fps)),
            "-i", "pipe:0",
            # Output: H.264 to RTMP
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-tune", "zerolatency",
            "-b:v", "2500k",
            "-maxrate", "3000k",
            "-bufsize", "6000k",
            "-pix_fmt", "yuv420p",
            "-g", str(int(fps * 2)),  # Keyframe every 2 seconds
            "-f", "flv",
            self._url,
        ]

        self._process = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        logger.info("RTMP output opened: %s (%dx%d @ %.0f fps)", self._url, width, height, fps)

    def write_frame(self, frame: np.ndarray) -> None:
        if self._process is None or self._process.poll() is not None:
            return

        try:
            # Resize if needed
            if frame.shape[1] != self._width or frame.shape[0] != self._height:
                import cv2
                frame = cv2.resize(frame, (self._width, self._height))

            self._process.stdin.write(frame.tobytes())
        except BrokenPipeError:
            logger.error("RTMP output pipe broken - stream may have disconnected")
        except Exception as e:
            logger.error("RTMP write error: %s", e)

    def close(self) -> None:
        if self._process is not None:
            try:
                self._process.stdin.close()
            except Exception:
                pass
            try:
                self._process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._process.kill()
            self._process = None
            logger.info("RTMP output closed: %s", self._url)

    @property
    def is_open(self) -> bool:
        return self._process is not None and self._process.poll() is None
