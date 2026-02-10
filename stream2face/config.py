"""Configuration loading and validation."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class InputConfig:
    type: str = "webcam"
    webcam_index: int = 0
    rtmp_url: str = ""
    file_path: str = ""
    width: int = 1280
    height: int = 720
    fps: int = 30


@dataclass
class FaceSwapConfig:
    enabled: bool = True
    target_face_image: str = ""
    enhancer_enabled: bool = True
    det_size: int = 640
    swap_model: str = "inswapper_128.onnx"


@dataclass
class VoiceConfig:
    enabled: bool = False
    rvc_model_path: str = ""
    rvc_index_path: str = ""
    f0_method: str = "rmvpe"
    f0_up_key: int = 0
    index_rate: float = 0.75


@dataclass
class OutputConfig:
    virtual_camera: bool = True
    rtmp_url: str = ""
    width: int = 1280
    height: int = 720
    fps: int = 30


@dataclass
class PerformanceConfig:
    gpu_id: int = 0
    processing_width: int = 640
    max_buffer_size: int = 4
    audio_chunk_ms: int = 100


@dataclass
class AppConfig:
    input: InputConfig = field(default_factory=InputConfig)
    face_swap: FaceSwapConfig = field(default_factory=FaceSwapConfig)
    voice: VoiceConfig = field(default_factory=VoiceConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    performance: PerformanceConfig = field(default_factory=PerformanceConfig)

    @property
    def models_dir(self) -> Path:
        return Path(__file__).parent / "models"


def _dict_to_dataclass(cls, data: dict):
    """Recursively convert a dict to a dataclass, ignoring unknown keys."""
    if data is None:
        return cls()
    filtered = {}
    for f in cls.__dataclass_fields__:
        if f in data:
            filtered[f] = data[f]
    return cls(**filtered)


def load_config(path: str | Path | None = None) -> AppConfig:
    """Load configuration from a YAML file, falling back to defaults."""
    if path is None:
        path = Path(__file__).parent.parent / "config.yaml"
    path = Path(path)

    if not path.exists():
        return AppConfig()

    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    return AppConfig(
        input=_dict_to_dataclass(InputConfig, raw.get("input")),
        face_swap=_dict_to_dataclass(FaceSwapConfig, raw.get("face_swap")),
        voice=_dict_to_dataclass(VoiceConfig, raw.get("voice")),
        output=_dict_to_dataclass(OutputConfig, raw.get("output")),
        performance=_dict_to_dataclass(PerformanceConfig, raw.get("performance")),
    )
