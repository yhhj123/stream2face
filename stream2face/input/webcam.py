"""Webcam input source using OpenCV."""

from __future__ import annotations

import logging

import cv2
import numpy as np

from stream2face.input.base import InputSource

logger = logging.getLogger(__name__)


class WebcamSource(InputSource):
    """Capture video frames from a webcam using OpenCV."""

    def __init__(self, index: int = 0, width: int = 1280, height: int = 720, fps: int = 30):
        self._index = index
        self._width = width
        self._height = height
        self._fps = fps
        self._cap: cv2.VideoCapture | None = None

    def open(self) -> None:
        self._cap = cv2.VideoCapture(self._index, cv2.CAP_DSHOW)
        if not self._cap.isOpened():
            # Fallback without DirectShow
            self._cap = cv2.VideoCapture(self._index)

        if not self._cap.isOpened():
            raise RuntimeError(f"Failed to open webcam {self._index}")

        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self._width)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self._height)
        self._cap.set(cv2.CAP_PROP_FPS, self._fps)
        self._cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        actual_w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        actual_fps = self._cap.get(cv2.CAP_PROP_FPS)
        logger.info("Webcam %d opened: %dx%d @ %.1f fps", self._index, actual_w, actual_h, actual_fps)

    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        if self._cap is None or not self._cap.isOpened():
            return False, None
        ret, frame = self._cap.read()
        if not ret:
            return False, None
        return True, frame

    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
            logger.info("Webcam %d closed", self._index)

    def get_fps(self) -> float:
        if self._cap and self._cap.isOpened():
            return self._cap.get(cv2.CAP_PROP_FPS)
        return float(self._fps)

    def get_resolution(self) -> tuple[int, int]:
        if self._cap and self._cap.isOpened():
            w = int(self._cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(self._cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return w, h
        return self._width, self._height

    @property
    def is_open(self) -> bool:
        return self._cap is not None and self._cap.isOpened()
