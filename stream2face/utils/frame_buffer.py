"""Thread-safe ring buffer for decoupling pipeline stages."""

from __future__ import annotations

import collections
import threading
from typing import Any


class ThreadSafeFrameBuffer:
    """Fixed-size ring buffer with blocking get and drop-oldest put.

    Used to decouple video capture, processing, and output threads.
    When the buffer is full, new items replace the oldest automatically,
    preventing unbounded latency accumulation.
    """

    def __init__(self, maxsize: int = 4):
        self._buffer: collections.deque = collections.deque(maxlen=maxsize)
        self._lock = threading.Lock()
        self._not_empty = threading.Condition(self._lock)
        self._maxsize = maxsize

    def put(self, item: Any) -> None:
        """Add an item. If full, the oldest item is automatically dropped."""
        with self._lock:
            self._buffer.append(item)
            self._not_empty.notify()

    def get(self, timeout: float = 0.1) -> Any | None:
        """Get the oldest item. Blocks up to `timeout` seconds if empty."""
        with self._lock:
            if not self._buffer:
                self._not_empty.wait(timeout=timeout)
            try:
                return self._buffer.popleft()
            except IndexError:
                return None

    def peek(self) -> Any | None:
        """Return the newest item without removing it."""
        with self._lock:
            if self._buffer:
                return self._buffer[-1]
            return None

    def clear(self) -> None:
        """Remove all items from the buffer."""
        with self._lock:
            self._buffer.clear()

    @property
    def size(self) -> int:
        with self._lock:
            return len(self._buffer)

    @property
    def empty(self) -> bool:
        with self._lock:
            return len(self._buffer) == 0
