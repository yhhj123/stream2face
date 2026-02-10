"""Abstract base class for input sources."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np


class InputSource(ABC):
    """Base class for all video input sources."""

    @abstractmethod
    def open(self) -> None:
        """Open the input source."""
        ...

    @abstractmethod
    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        """Read a single video frame.

        Returns:
            Tuple of (success, frame). Frame is BGR numpy array or None.
        """
        ...

    @abstractmethod
    def close(self) -> None:
        """Release the input source."""
        ...

    @abstractmethod
    def get_fps(self) -> float:
        """Get the frame rate of the input source."""
        ...

    @abstractmethod
    def get_resolution(self) -> tuple[int, int]:
        """Get (width, height) of the input source."""
        ...

    @property
    @abstractmethod
    def is_open(self) -> bool:
        """Whether the input source is currently open."""
        ...
