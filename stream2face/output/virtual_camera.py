"""Virtual camera output using pyvirtualcam."""

from __future__ import annotations

import logging

import cv2
import numpy as np

from stream2face.output.base import OutputSink

logger = logging.getLogger(__name__)


class VirtualCameraOutput(OutputSink):
    """Send processed video frames to a virtual camera for OBS."""

    def __init__(self):
        self._cam = None
        self._width = 0
        self._height = 0

    def open(self, width: int, height: int, fps: float) -> None:
        import pyvirtualcam

        self._width = width
        self._height = height
        self._cam = pyvirtualcam.Camera(width=width, height=height, fps=fps)
        logger.info(
            "Virtual camera opened: %s (%dx%d @ %.0f fps)",
            self._cam.device, width, height, fps,
        )

    def write_frame(self, frame: np.ndarray) -> None:
        if self._cam is None:
            return

        # Resize if needed
        h, w = frame.shape[:2]
        if w != self._width or h != self._height:
            frame = cv2.resize(frame, (self._width, self._height))

        # OpenCV uses BGR, pyvirtualcam expects RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self._cam.send(rgb_frame)
        self._cam.sleep_until_next_frame()

    def close(self) -> None:
        if self._cam is not None:
            self._cam.close()
            self._cam = None
            logger.info("Virtual camera closed")

    @property
    def is_open(self) -> bool:
        return self._cam is not None
