"""RVC (Retrieval-based Voice Conversion) inference engine."""

from __future__ import annotations

import io
import logging
import tempfile
from pathlib import Path

import numpy as np
from scipy.io import wavfile

logger = logging.getLogger(__name__)


class RVCEngine:
    """Wraps rvc-python for real-time voice conversion.

    Note: rvc-python primarily works with file I/O. For real-time use,
    we convert numpy arrays to/from temporary WAV files. This adds some
    overhead but provides a working solution. Future optimization could
    extract the core inference pipeline for direct numpy processing.
    """

    def __init__(self, gpu_id: int = 0):
        self._gpu_id = gpu_id
        self._rvc = None
        self._loaded = False
        self._model_path: str = ""
        self._f0_method: str = "rmvpe"
        self._f0_up_key: int = 0
        self._index_rate: float = 0.75

    def load_model(
        self,
        model_path: str,
        index_path: str = "",
        f0_method: str = "rmvpe",
        f0_up_key: int = 0,
        index_rate: float = 0.75,
    ) -> bool:
        """Load an RVC voice model.

        Args:
            model_path: Path to .pth model file.
            index_path: Optional path to .index file for better quality.
            f0_method: Pitch extraction method (rmvpe, harvest, crepe).
            f0_up_key: Pitch shift in semitones.
            index_rate: Index feature ratio (0-1).

        Returns:
            True if model loaded successfully.
        """
        try:
            from rvc_python.infer import RVCInference

            device = f"cuda:{self._gpu_id}"
            self._rvc = RVCInference(device=device)
            self._rvc.load_model(model_path)

            if index_path:
                self._rvc.set_params(
                    f0method=f0_method,
                    f0up_key=f0_up_key,
                    index_rate=index_rate,
                    index_path=index_path,
                )
            else:
                self._rvc.set_params(
                    f0method=f0_method,
                    f0up_key=f0_up_key,
                )

            self._model_path = model_path
            self._f0_method = f0_method
            self._f0_up_key = f0_up_key
            self._index_rate = index_rate
            self._loaded = True

            logger.info("RVC model loaded: %s", Path(model_path).name)
            return True

        except ImportError:
            logger.error("rvc-python not installed. Install with: pip install rvc-python")
            return False
        except Exception as e:
            logger.error("Failed to load RVC model: %s", e)
            return False

    @property
    def loaded(self) -> bool:
        return self._loaded

    def convert_chunk(self, audio_chunk: np.ndarray, sample_rate: int = 44100) -> np.ndarray:
        """Convert a single audio chunk using the loaded RVC model.

        Args:
            audio_chunk: Float32 numpy array of audio samples.
            sample_rate: Sample rate of the audio.

        Returns:
            Converted audio chunk as float32 numpy array.
        """
        if not self._loaded or self._rvc is None:
            return audio_chunk

        try:
            # Convert numpy array to temporary WAV file
            # (rvc-python requires file I/O)
            audio_int16 = (audio_chunk * 32767).astype(np.int16)
            if audio_int16.ndim > 1:
                audio_int16 = audio_int16[:, 0]  # Mono

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_in:
                wavfile.write(tmp_in.name, sample_rate, audio_int16)
                tmp_in_path = tmp_in.name

            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_out:
                tmp_out_path = tmp_out.name

            # Run RVC inference
            self._rvc.infer_file(tmp_in_path, tmp_out_path)

            # Read back the converted audio
            out_rate, out_data = wavfile.read(tmp_out_path)
            result = out_data.astype(np.float32) / 32767.0

            # Reshape to match input
            if audio_chunk.ndim > 1:
                result = result.reshape(-1, 1)

            # Cleanup temp files
            Path(tmp_in_path).unlink(missing_ok=True)
            Path(tmp_out_path).unlink(missing_ok=True)

            return result

        except Exception as e:
            logger.debug("Voice conversion error: %s", e)
            return audio_chunk
