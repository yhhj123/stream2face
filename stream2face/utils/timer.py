"""FPS counter and latency tracking."""

from __future__ import annotations

import time


class FPSCounter:
    """Tracks frames per second with a sliding window."""

    def __init__(self, window_size: int = 30):
        self._window_size = window_size
        self._timestamps: list[float] = []

    def tick(self) -> None:
        """Record a frame timestamp."""
        now = time.perf_counter()
        self._timestamps.append(now)
        if len(self._timestamps) > self._window_size:
            self._timestamps = self._timestamps[-self._window_size:]

    @property
    def fps(self) -> float:
        """Current FPS based on recent timestamps."""
        if len(self._timestamps) < 2:
            return 0.0
        elapsed = self._timestamps[-1] - self._timestamps[0]
        if elapsed <= 0:
            return 0.0
        return (len(self._timestamps) - 1) / elapsed
