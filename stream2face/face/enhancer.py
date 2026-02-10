"""Face enhancement using GFPGAN (ONNX)."""

from __future__ import annotations

import logging

import cv2
import numpy as np

from stream2face.utils.gpu import get_onnx_providers
from stream2face.utils.model_manager import get_model_path

logger = logging.getLogger(__name__)


class FaceEnhancer:
    """Enhance face quality after swapping using GFPGAN.

    This is optional and trades processing speed for quality.
    If the GFPGAN model is not available, enhance() returns the input unchanged.
    """

    def __init__(self, gpu_id: int = 0):
        self._gpu_id = gpu_id
        self._session = None
        self._available = False

    def load(self) -> None:
        """Load the GFPGAN ONNX model."""
        model_path = get_model_path("GFPGANv1.4.onnx")
        if not model_path.exists():
            logger.warning(
                "GFPGAN model not found at %s. Face enhancement disabled.",
                model_path,
            )
            return

        try:
            import onnxruntime
            providers = get_onnx_providers(self._gpu_id)
            self._session = onnxruntime.InferenceSession(str(model_path), providers=providers)
            self._available = True
            logger.info("FaceEnhancer loaded: GFPGANv1.4")
        except Exception as e:
            logger.warning("Failed to load GFPGAN: %s", e)

    @property
    def available(self) -> bool:
        return self._available

    def enhance(self, frame: np.ndarray, bbox: np.ndarray) -> np.ndarray:
        """Enhance the face region in the frame.

        Args:
            frame: BGR numpy array (H, W, 3).
            bbox: Face bounding box [x1, y1, x2, y2].

        Returns:
            Frame with enhanced face region.
        """
        if not self._available or self._session is None:
            return frame

        try:
            x1, y1, x2, y2 = [int(v) for v in bbox[:4]]
            h, w = frame.shape[:2]
            # Clamp to frame bounds
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)

            face_crop = frame[y1:y2, x1:x2]
            if face_crop.size == 0:
                return frame

            # Preprocess: resize to 512x512, normalize to [-1, 1]
            input_size = 512
            face_resized = cv2.resize(face_crop, (input_size, input_size))
            face_input = face_resized.astype(np.float32) / 255.0
            face_input = (face_input - 0.5) / 0.5
            face_input = face_input.transpose(2, 0, 1)[np.newaxis, ...]  # NCHW

            # Run inference
            input_name = self._session.get_inputs()[0].name
            output = self._session.run(None, {input_name: face_input})[0]

            # Postprocess: denormalize, resize back
            output = output.squeeze().transpose(1, 2, 0)  # HWC
            output = (output * 0.5 + 0.5) * 255.0
            output = np.clip(output, 0, 255).astype(np.uint8)
            output = cv2.resize(output, (x2 - x1, y2 - y1))

            # Paste back
            result = frame.copy()
            result[y1:y2, x1:x2] = output
            return result

        except Exception as e:
            logger.debug("Face enhancement failed: %s", e)
            return frame
