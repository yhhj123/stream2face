"""GPU detection and monitoring utilities."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def get_onnx_providers(gpu_id: int = 0) -> list:
    """Return ONNX Runtime execution providers, preferring CUDA."""
    providers = []
    try:
        import onnxruntime
        available = onnxruntime.get_available_providers()
        if "CUDAExecutionProvider" in available:
            providers.append(("CUDAExecutionProvider", {"device_id": str(gpu_id)}))
            logger.info("Using CUDA GPU %d for ONNX Runtime", gpu_id)
        providers.append("CPUExecutionProvider")
    except ImportError:
        providers.append("CPUExecutionProvider")
        logger.warning("onnxruntime not installed, using CPU only")
    return providers


def get_gpu_info() -> dict | None:
    """Get GPU name and memory info using PyTorch."""
    try:
        import torch
        if torch.cuda.is_available():
            props = torch.cuda.get_device_properties(0)
            return {
                "name": props.name,
                "total_memory_mb": props.total_mem // (1024 * 1024),
                "cuda_version": torch.version.cuda,
            }
    except Exception:
        pass
    return None


def log_gpu_status() -> None:
    """Log current GPU information."""
    info = get_gpu_info()
    if info:
        logger.info(
            "GPU: %s | VRAM: %d MB | CUDA: %s",
            info["name"], info["total_memory_mb"], info["cuda_version"],
        )
    else:
        logger.warning("No CUDA GPU detected. Performance will be limited.")
