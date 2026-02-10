"""Face detection using InsightFace."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import numpy as np

from stream2face.utils.gpu import get_onnx_providers
from stream2face.utils.model_manager import MODELS_DIR

if TYPE_CHECKING:
    from insightface.app.common import Face

logger = logging.getLogger(__name__)


class FaceDetector:
    """Detect and analyze faces in video frames using InsightFace."""

    def __init__(self, det_size: int = 640, gpu_id: int = 0):
        self._det_size = det_size
        self._gpu_id = gpu_id
        self._app = None

    def load(self) -> None:
        """Load the face analysis model."""
        from insightface.app import FaceAnalysis

        providers = get_onnx_providers(self._gpu_id)
        self._app = FaceAnalysis(
            name="buffalo_l",
            root=str(MODELS_DIR),
            providers=providers,
        )
        self._app.prepare(ctx_id=self._gpu_id, det_size=(self._det_size, self._det_size))
        logger.info("FaceDetector loaded (det_size=%d, gpu=%d)", self._det_size, self._gpu_id)

    def detect(self, frame: np.ndarray) -> list[Face]:
        """Detect all faces in a frame.

        Args:
            frame: BGR numpy array (H, W, 3).

        Returns:
            List of detected Face objects with embeddings and landmarks.
        """
        if self._app is None:
            raise RuntimeError("FaceDetector not loaded. Call load() first.")
        return self._app.get(frame)

    def get_best_face(self, frame: np.ndarray) -> Face | None:
        """Detect faces and return the largest one (by bounding box area)."""
        faces = self.detect(frame)
        if not faces:
            return None
        return max(faces, key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1]))

    @staticmethod
    def compute_similarity(face1: Face, face2: Face) -> float:
        """Compute cosine similarity between two face embeddings."""
        e1 = face1.embedding / np.linalg.norm(face1.embedding)
        e2 = face2.embedding / np.linalg.norm(face2.embedding)
        return float(np.dot(e1, e2))
