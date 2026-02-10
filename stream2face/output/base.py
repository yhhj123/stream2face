"""Abstract base class for output sinks."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class OutputSink(ABC):
    """Base class for all video output destinations."""

    @abstractmethod
    def open(self, width: int, height: int, fps: float) -> None:
        """Open the output sink with given parameters."""
        ...

    @abstractmethod
    def write_frame(self, frame: np.ndarray) -> None:
        """Write a single frame to the output.

        Args:
            frame: BGR numpy array (H, W, 3).
        """
        ...

    @abstractmethod
    def close(self) -> None:
        """Close the output sink and release resources."""
        ...

    @property
    @abstractmethod
    def is_open(self) -> bool:
        """Whether the output sink is currently open."""
        ...
