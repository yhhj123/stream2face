# stream2face

Real-time streaming face swap and voice conversion software. Supports webcam, RTMP stream, and video file input with virtual camera and RTMP output for OBS.

## Features

- **Real-time face swap** using InsightFace (inswapper)
- **Voice conversion** using RVC (Retrieval-based Voice Conversion)
- **Virtual camera output** for OBS via pyvirtualcam
- **RTMP input/output** for streaming workflows
- **Web UI** (Gradio) for easy control and live preview
- **GPU accelerated** with CUDA

## Requirements

- Python 3.10 or 3.11
- NVIDIA GPU with CUDA support (RTX 3060+ recommended)
- OBS Studio (for virtual camera)
- FFmpeg (for RTMP streaming)

## Quick Start

```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download models
python scripts/download_models.py

# 4. Manually download inswapper_128.onnx
#    Place it in stream2face/models/inswapper_128.onnx

# 5. Run
python run.py
```

Open http://localhost:7860 in your browser.

## Usage

1. **Upload a target face** - Upload a clear photo of the face you want to use
2. **Select input source** - Webcam, RTMP stream, or video file
3. **Enable outputs** - Virtual Camera (for OBS), RTMP output, or both
4. **Click Start** - The pipeline will begin processing

### OBS Setup

1. Start stream2face with Virtual Camera enabled
2. In OBS, add a new "Video Capture Device" source
3. Select the virtual camera device (e.g., "OBS Virtual Camera")

### Voice Conversion

**快速开始** (详见 [VOICE_QUICKSTART.md](VOICE_QUICKSTART.md)):

1. **下载 RVC 模型** (推荐来源):
   - HuggingFace: https://huggingface.co/models?search=rvc
   - Weights.gg: https://weights.gg/
   - 百度网盘/阿里云盘: 搜索 "RVC 模型"

2. 将 `.pth` 和 `.index` 文件放到 `stream2face/models/rvc/`

3. 启动应用，在 Web UI 中:
   - 启用 "Enable Voice Change"
   - 选择你的模型
   - 调整音高偏移 (Pitch Shift)

4. 点击 Start 开始

**辅助工具**:
```bash
# 检查模型和获取下载指南
python scripts/download_rvc_model.py
```

## Documentation

完整文档位于 `docs/` 目录:

- **[架构设计](docs/ARCHITECTURE.md)** - 系统设计和技术架构
- **[API 文档](docs/API.md)** - 完整 API 参考
- **[开发指南](docs/DEVELOPMENT.md)** - 开发环境设置和贡献指南
- **[配置指南](docs/CONFIGURATION.md)** - 详细配置说明和场景示例
- **[故障排查](docs/TROUBLESHOOTING.md)** - 常见问题解决方案

## Project Structure

```
stream2face/
├── run.py                    # Entry point
├── config.yaml               # Configuration
├── docs/                     # Documentation
├── stream2face/
│   ├── app.py                # Gradio Web UI
│   ├── config.py             # Configuration loader
│   ├── orchestrator.py       # Pipeline coordinator
│   ├── input/                # Input sources (webcam, RTMP, file)
│   ├── face/                 # Face swap pipeline
│   ├── voice/                # Voice conversion pipeline
│   ├── output/               # Output sinks (virtual cam, RTMP)
│   ├── utils/                # Utilities
│   └── models/               # Model weights (gitignored)
```

## License

MIT License - see LICENSE file for details

## Contributing

Contributions are welcome! Please read [DEVELOPMENT.md](docs/DEVELOPMENT.md) for development guidelines.
