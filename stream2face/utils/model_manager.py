"""Model download and path management."""

from __future__ import annotations

import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

MODELS_DIR = Path(__file__).parent.parent / "models"

INSIGHTFACE_MODELS = {
    "buffalo_l": "models/buffalo_l",
    "inswapper_128.onnx": "models/inswapper_128.onnx",
}


def ensure_models_dir() -> Path:
    """Ensure the models directory exists."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    return MODELS_DIR


def get_model_path(name: str) -> Path:
    """Get the full path for a model file."""
    return MODELS_DIR / name


def check_model_exists(name: str) -> bool:
    """Check if a model file/directory exists."""
    path = get_model_path(name)
    return path.exists()


def list_rvc_models() -> list[str]:
    """List available RVC voice models (.pth files in models/rvc/)."""
    rvc_dir = MODELS_DIR / "rvc"
    if not rvc_dir.exists():
        rvc_dir.mkdir(parents=True, exist_ok=True)
        return []
    return [f.stem for f in rvc_dir.glob("*.pth")]


def get_required_models() -> list[dict]:
    """Return list of required models and their status."""
    models = []
    for name in ["buffalo_l", "inswapper_128.onnx"]:
        models.append({
            "name": name,
            "path": str(get_model_path(name)),
            "exists": check_model_exists(name),
        })
    return models
