"""Preview output for web UI display."""

from __future__ import annotations

import threading

import cv2
import numpy as np


class PreviewOutput:
    """Thread-safe holder for the latest processed frame.

    The web UI polls this to display a live preview.
    """

    def __init__(self):
        self._frame: np.ndarray | None = None
        self._lock = threading.Lock()

    def update(self, frame: np.ndarray) -> None:
        """Update with the latest processed frame."""
        with self._lock:
            self._frame = frame.copy()

    def get_frame(self) -> np.ndarray | None:
        """Get the latest frame as BGR numpy array."""
        with self._lock:
            if self._frame is not None:
                return self._frame.copy()
            return None

    def get_jpeg(self, quality: int = 80) -> bytes | None:
        """Get the latest frame encoded as JPEG bytes."""
        with self._lock:
            if self._frame is None:
                return None
            _, buf = cv2.imencode(".jpg", self._frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
            return buf.tobytes()

    def get_rgb(self) -> np.ndarray | None:
        """Get the latest frame as RGB numpy array (for Gradio)."""
        with self._lock:
            if self._frame is None:
                return None
            return cv2.cvtColor(self._frame, cv2.COLOR_BGR2RGB)
