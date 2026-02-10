"""Video file input source using OpenCV."""

from __future__ import annotations

import logging
import time

import cv2
import numpy as np

from stream2face.input.base import InputSource

logger = logging.getLogger(__name__)


class FileSource(InputSource):
    """Read video frames from a local file."""

    def __init__(self, file_path: str, loop: bool = True):
        self._file_path = file_path
        self._loop = loop
        self._cap: cv2.VideoCapture | None = None
        self._fps: float = 30.0
        self._frame_interval: float = 1.0 / 30.0
        self._last_frame_time: float = 0.0

    def open(self) -> None:
        self._cap = cv2.VideoCapture(self._file_path)
        if not self._cap.isOpened():
            raise RuntimeError(f"Failed to open video file: {self._file_path}")

        self._fps = self._cap.get(cv2.CAP_PROP_FPS) or 30.0
        self._frame_interval = 1.0 / self._fps
        self._last_frame_time = time.perf_counter()

        w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total = int(self._cap.get(cv2.CAP_PROP_FRAME_COUNT))
        logger.info("Video file opened: %s (%dx%d, %.1f fps, %d frames)", self._file_path, w, h, self._fps, total)

    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        if self._cap is None or not self._cap.isOpened():
            return False, None

        # Respect original FPS timing
        now = time.perf_counter()
        elapsed = now - self._last_frame_time
        if elapsed < self._frame_interval:
            time.sleep(self._frame_interval - elapsed)
        self._last_frame_time = time.perf_counter()

        ret, frame = self._cap.read()
        if not ret:
            if self._loop:
                self._cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                ret, frame = self._cap.read()
                if not ret:
                    return False, None
            else:
                return False, None
        return True, frame

    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
            logger.info("Video file closed: %s", self._file_path)

    def get_fps(self) -> float:
        return self._fps

    def get_resolution(self) -> tuple[int, int]:
        if self._cap and self._cap.isOpened():
            w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return w, h
        return 0, 0

    @property
    def is_open(self) -> bool:
        return self._cap is not None and self._cap.isOpened()
