"""Face swap pipeline: detect → swap → enhance."""

from __future__ import annotations

import logging

import cv2
import numpy as np

from stream2face.config import AppConfig
from stream2face.face.detector import FaceDetector
from stream2face.face.enhancer import FaceEnhancer
from stream2face.face.swapper import FaceSwapper

logger = logging.getLogger(__name__)


class FaceSwapPipeline:
    """Complete face swap pipeline combining detection, swapping, and enhancement.

    Usage:
        pipeline = FaceSwapPipeline(config)
        pipeline.load()
        pipeline.set_target_face("path/to/target.jpg")
        result = pipeline.process_frame(frame)
    """

    def __init__(self, config: AppConfig):
        self._config = config
        self._detector = FaceDetector(
            det_size=config.face_swap.det_size,
            gpu_id=config.performance.gpu_id,
        )
        self._swapper = FaceSwapper(
            model_name=config.face_swap.swap_model,
            gpu_id=config.performance.gpu_id,
        )
        self._enhancer = FaceEnhancer(gpu_id=config.performance.gpu_id)
        self._enhance_enabled = config.face_swap.enhancer_enabled
        self._frame_count = 0
        self._last_faces = []
        self._detect_interval = 3  # Run detection every N frames

    def load(self) -> None:
        """Load all models."""
        logger.info("Loading face swap pipeline models...")
        self._detector.load()
        self._swapper.load()
        if self._enhance_enabled:
            self._enhancer.load()
        logger.info("Face swap pipeline ready")

    def set_target_face(self, image_path: str) -> bool:
        """Load a target face from an image file.

        The face in this image will be used to replace faces in video frames.

        Args:
            image_path: Path to an image containing the target face.

        Returns:
            True if a face was found and set, False otherwise.
        """
        img = cv2.imread(image_path)
        if img is None:
            logger.error("Failed to read image: %s", image_path)
            return False

        face = self._detector.get_best_face(img)
        if face is None:
            logger.error("No face detected in: %s", image_path)
            return False

        self._swapper.set_source_face(face)
        logger.info("Target face set from: %s", image_path)
        return True

    def process_frame(self, frame: np.ndarray) -> np.ndarray:
        """Process a single video frame through the full pipeline.

        Args:
            frame: BGR numpy array (H, W, 3).

        Returns:
            Processed frame with faces swapped (and optionally enhanced).
        """
        if not self._swapper.has_source_face:
            return frame

        self._frame_count += 1

        # Skip-frame optimization: full detection every N frames
        if self._frame_count % self._detect_interval == 1 or not self._last_faces:
            faces = self._detector.detect(frame)
            self._last_faces = faces
        else:
            faces = self._last_faces

        if not faces:
            return frame

        try:
            # Swap all detected faces
            result = self._swapper.swap_all(frame, faces)

            # Optional enhancement
            if self._enhance_enabled and self._enhancer.available:
                for face in faces:
                    result = self._enhancer.enhance(result, face.bbox)

            return result
        except Exception as e:
            logger.debug("Frame processing error: %s", e)
            return frame

    @property
    def ready(self) -> bool:
        """Whether the pipeline has a source face and is ready to process."""
        return self._swapper.has_source_face
