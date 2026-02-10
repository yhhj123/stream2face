"""Face swapping using InsightFace inswapper model."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import numpy as np

from stream2face.utils.gpu import get_onnx_providers
from stream2face.utils.model_manager import get_model_path

if TYPE_CHECKING:
    from insightface.app.common import Face

logger = logging.getLogger(__name__)


class FaceSwapper:
    """Swap faces in video frames using the inswapper model."""

    def __init__(self, model_name: str = "inswapper_128.onnx", gpu_id: int = 0):
        self._model_name = model_name
        self._gpu_id = gpu_id
        self._model = None
        self._source_face: Face | None = None

    def load(self) -> None:
        """Load the face swap model."""
        import insightface

        model_path = str(get_model_path(self._model_name))
        providers = get_onnx_providers(self._gpu_id)
        self._model = insightface.model_zoo.get_model(model_path, providers=providers)
        logger.info("FaceSwapper loaded: %s", self._model_name)

    def set_source_face(self, face: Face) -> None:
        """Set the source face (the face to paste onto targets).

        Args:
            face: A Face object detected from the source/target image.
        """
        self._source_face = face
        logger.info("Source face set for swapping")

    @property
    def has_source_face(self) -> bool:
        return self._source_face is not None

    def swap(self, frame: np.ndarray, target_face: Face) -> np.ndarray:
        """Swap target_face in frame with the source face.

        Args:
            frame: BGR numpy array (H, W, 3).
            target_face: Detected face in the frame to be replaced.

        Returns:
            Frame with the face swapped.
        """
        if self._model is None:
            raise RuntimeError("FaceSwapper not loaded. Call load() first.")
        if self._source_face is None:
            raise RuntimeError("No source face set. Call set_source_face() first.")

        return self._model.get(frame, target_face, self._source_face, paste_back=True)

    def swap_all(self, frame: np.ndarray, target_faces: list[Face]) -> np.ndarray:
        """Swap all detected faces in the frame.

        Args:
            frame: BGR numpy array (H, W, 3).
            target_faces: List of detected faces to replace.

        Returns:
            Frame with all faces swapped.
        """
        result = frame
        for face in target_faces:
            result = self.swap(result, face)
        return result
