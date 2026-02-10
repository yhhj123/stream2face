"""Real-time audio capture and playback using sounddevice."""

from __future__ import annotations

import collections
import logging
import threading

import numpy as np

logger = logging.getLogger(__name__)


class AudioCapture:
    """Capture audio from a microphone in real-time."""

    def __init__(
        self,
        device_index: int | None = None,
        sample_rate: int = 44100,
        chunk_duration_ms: int = 100,
        channels: int = 1,
    ):
        self._device_index = device_index
        self._sample_rate = sample_rate
        self._channels = channels
        self._chunk_size = int(sample_rate * chunk_duration_ms / 1000)
        self._buffer: collections.deque = collections.deque(maxlen=50)
        self._stream = None

    def start(self) -> None:
        import sounddevice as sd

        self._stream = sd.InputStream(
            device=self._device_index,
            samplerate=self._sample_rate,
            channels=self._channels,
            callback=self._callback,
            blocksize=self._chunk_size,
            dtype="float32",
        )
        self._stream.start()
        logger.info(
            "Audio capture started (device=%s, rate=%d, chunk=%d)",
            self._device_index, self._sample_rate, self._chunk_size,
        )

    def _callback(self, indata, frames, time_info, status):
        if status:
            logger.debug("Audio capture status: %s", status)
        self._buffer.append(indata.copy())

    def read_chunk(self) -> np.ndarray | None:
        """Read the next audio chunk. Returns None if no data available."""
        try:
            return self._buffer.popleft()
        except IndexError:
            return None

    def stop(self) -> None:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
            logger.info("Audio capture stopped")

    @property
    def sample_rate(self) -> int:
        return self._sample_rate


class AudioPlayback:
    """Play audio through speakers/headphones in real-time."""

    def __init__(
        self,
        device_index: int | None = None,
        sample_rate: int = 44100,
        channels: int = 1,
        chunk_duration_ms: int = 100,
    ):
        self._device_index = device_index
        self._sample_rate = sample_rate
        self._channels = channels
        self._chunk_size = int(sample_rate * chunk_duration_ms / 1000)
        self._buffer: collections.deque = collections.deque(maxlen=50)
        self._stream = None

    def start(self) -> None:
        import sounddevice as sd

        self._stream = sd.OutputStream(
            device=self._device_index,
            samplerate=self._sample_rate,
            channels=self._channels,
            callback=self._callback,
            blocksize=self._chunk_size,
            dtype="float32",
        )
        self._stream.start()
        logger.info("Audio playback started")

    def _callback(self, outdata, frames, time_info, status):
        try:
            chunk = self._buffer.popleft()
            # Ensure correct shape
            if chunk.shape[0] < frames:
                outdata[:chunk.shape[0]] = chunk
                outdata[chunk.shape[0]:] = 0
            else:
                outdata[:] = chunk[:frames]
        except IndexError:
            outdata.fill(0)

    def write_chunk(self, audio: np.ndarray) -> None:
        """Queue an audio chunk for playback."""
        self._buffer.append(audio)

    def stop(self) -> None:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
            logger.info("Audio playback stopped")
