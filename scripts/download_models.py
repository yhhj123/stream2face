"""Download required model weights for stream2face.

Usage:
    python scripts/download_models.py

Models downloaded:
    - InsightFace buffalo_l (face detection + recognition)
    - inswapper_128.onnx (face swap model)

Note: Models are large (several hundred MB). Ensure you have sufficient disk space.
The InsightFace models will be downloaded automatically by the insightface library
on first use. This script pre-downloads them to avoid delays during runtime.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from stream2face.utils.model_manager import ensure_models_dir, get_model_path, MODELS_DIR


def download_insightface_models():
    """Download InsightFace models using the library's built-in downloader."""
    print("Downloading InsightFace buffalo_l model...")
    try:
        from insightface.app import FaceAnalysis
        app = FaceAnalysis(
            name="buffalo_l",
            root=str(MODELS_DIR),
            providers=["CPUExecutionProvider"],
        )
        app.prepare(ctx_id=-1, det_size=(640, 640))
        print("InsightFace buffalo_l model downloaded successfully.")
    except Exception as e:
        print(f"Error downloading InsightFace models: {e}")
        print("You may need to download buffalo_l manually.")
        print(f"Place model files in: {MODELS_DIR / 'buffalo_l'}")


def check_inswapper():
    """Check for inswapper model and provide download instructions."""
    path = get_model_path("inswapper_128.onnx")
    if path.exists():
        print(f"inswapper_128.onnx found at {path}")
    else:
        print(f"\ninswapper_128.onnx not found at {path}")
        print("Please download it manually:")
        print("  1. Visit: https://github.com/deepinsight/insightface/issues/2278")
        print("  2. Download inswapper_128.onnx")
        print(f"  3. Place it in: {MODELS_DIR}")


def main():
    ensure_models_dir()
    print(f"Models directory: {MODELS_DIR}\n")

    download_insightface_models()
    print()
    check_inswapper()

    print("\nDone. You can now run stream2face.")


if __name__ == "__main__":
    main()
