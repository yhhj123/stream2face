# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

stream2face is a real-time streaming face swap and voice conversion system. It processes video frames and audio through a multi-threaded pipeline using GPU acceleration (CUDA).

**Critical**: Python 3.10 or 3.11 only. Python 3.12+ is not compatible with InsightFace and other ML dependencies.

## Development Setup

```bash
# Create virtual environment with Python 3.11
uv venv .venv --python 3.11
# or: py -3.11 -m venv .venv

# Activate
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Install dependencies (note: insightface may be commented out due to C++ compiler requirement)
pip install -r requirements.txt
# or: uv pip install -r requirements.txt

# Download models
python scripts/download_models.py

# Run application
python run.py
# Gradio UI opens at http://localhost:7861 (note: port changed from default 7860)
```

## Core Architecture

### Multi-Threaded Pipeline with Ring Buffers

The system uses **5 daemon threads + main thread (Gradio)**:

1. **T1 (video-capture)**: Reads frames from input source → `raw_frame_buf`
2. **T2 (face-process)**: Face detection/swap/enhance → `processed_frame_buf`
3. **T3 (video-output)**: Outputs to virtual camera/RTMP
4. **T4+T5 (voice-process)**: Audio capture → RVC conversion → playback (single thread)
5. **Main thread**: Gradio web UI on port 7861 with `share=True`

**Key architectural decision**: ThreadSafeFrameBuffer uses `collections.deque(maxlen=4)` with automatic drop-oldest behavior. This prevents latency accumulation by discarding old frames when the buffer is full, maintaining a fixed maximum latency of ~133ms @ 30fps.

### Central Orchestrator Pattern

`PipelineOrchestrator` (orchestrator.py) is the single entry point that:
- Manages all thread lifecycle
- Owns all buffers and components
- Provides dynamic reconfiguration (`update_target_face`, `update_voice_model`)
- Implements graceful degradation (passes through unprocessed frames on error)

### Module Structure

- **input/**: InputSource implementations (webcam, file, rtmp) - abstract base pattern
- **face/**: FaceDetector → FaceSwapper → FaceEnhancer pipeline
- **voice/**: AudioCapture → RVCEngine → AudioPlayback pipeline
- **output/**: OutputSink implementations (virtual_camera, rtmp_output, preview)
- **utils/**: ThreadSafeFrameBuffer, FPSCounter, GPU utilities

## Model Files

Models are gitignored and must be downloaded separately:

```
stream2face/models/
├── buffalo_l/              # InsightFace detection model (auto-downloaded by library)
├── inswapper_128.onnx      # Face swap model (manual download required)
├── GFPGANv1.4.onnx         # Optional face enhancement
└── rvc/                    # User-provided RVC voice models (.pth + .index)
```

**Critical**: `inswapper_128.onnx` must be manually downloaded from InsightFace releases and placed in `stream2face/models/`. The download script cannot fetch this automatically.

## Configuration System

`config.yaml` is loaded into nested dataclasses:
- `InputConfig`, `FaceSwapConfig`, `VoiceConfig`, `OutputConfig`, `PerformanceConfig`
- All wrapped in `AppConfig` via `load_config()`
- Configuration can be overridden via environment variables (prefix: `STREAM2FACE_`)

## Performance Optimization

### Skip-Frame Detection
Face detection runs every N frames (default: 3) to reduce GPU load. Intermediate frames reuse the last detected bounding boxes. Implemented in `face/pipeline.py`:

```python
if self._frame_count % self._detect_interval == 1:
    faces = self._detector.detect(frame)  # Full detection
    self._last_faces = faces
else:
    faces = self._last_faces  # Reuse last result
```

### GPU Memory Management
- All models use the same GPU ID (`performance.gpu_id`)
- ONNX models use CUDAExecutionProvider
- PyTorch models use `device=f"cuda:{gpu_id}"`
- Face enhancement (GFPGAN) is disabled by default in config to save ~1GB VRAM

## Error Handling Strategy

The pipeline implements **graceful degradation**:
- Errors in face processing → pass through original frame
- Output sink errors → continue with other sinks
- No cascading failures between threads

Example pattern:
```python
try:
    if self._face_pipeline and self._face_pipeline.ready:
        frame = self._face_pipeline.process_frame(frame)
except Exception as e:
    logger.error("Face processing error: %s", e)
    # frame remains unmodified - pass through
self._processed_frame_buf.put(frame)
```

## Working with the Codebase

### Adding a New Input Source

1. Inherit from `InputSource` (input/base.py)
2. Implement: `open()`, `read_frame()`, `close()`, `get_fps()`, `get_resolution()`, `is_open`
3. Register in `orchestrator._create_input_source()`
4. Add configuration option to `InputConfig`

### Adding a New Output Sink

1. Inherit from `OutputSink` (output/base.py)
2. Implement: `open(width, height, fps)`, `write_frame(frame)`, `close()`, `is_open`
3. Register in `orchestrator._create_output_sinks()`

### Modifying the Processing Pipeline

Face swap pipeline stages are independent and composable:
- `FaceDetector` → list of Face objects with embeddings
- `FaceSwapper` → replaces target face with source face
- `FaceEnhancer` → post-processes face region

Each can be modified independently. The pipeline orchestrates them in `face/pipeline.py`.

## Testing and Debugging

```bash
# Run with debug logging
# Edit app.py: logging.basicConfig(level=logging.DEBUG)
python run.py

# Test specific module
python -c "from stream2face.face.detector import FaceDetector; d = FaceDetector(); d.load()"

# Check GPU availability
python -c "import torch; print(torch.cuda.is_available())"
```

## Known Limitations

1. **Single virtual camera instance**: OBS backend only supports one camera at a time
2. **RVC file I/O overhead**: rvc-python uses temporary WAV files, adding ~10-20ms latency per audio chunk
3. **Python version lock**: 3.12+ breaks InsightFace and other dependencies
4. **Model files not in git**: Users must manually download inswapper_128.onnx

## FFmpeg Integration

RTMP input/output uses FFmpeg subprocesses:
- Input: `ffmpeg -i <url> -f rawvideo -pix_fmt bgr24 pipe:1`
- Output: `ffmpeg -f rawvideo -pix_fmt bgr24 -i pipe:0 -c:v libx264 -preset ultrafast -f flv <url>`

Frames are read/written as raw BGR24 bytes via stdin/stdout pipes.

## Documentation

Comprehensive docs in `docs/`:
- `ARCHITECTURE.md` - Threading model, buffer design, component details
- `API.md` - Complete API reference for all modules
- `CONFIGURATION.md` - Config options and scenario examples
- `DEVELOPMENT.md` - Setup, testing, contribution guidelines
- `TROUBLESHOOTING.md` - Common issues and solutions

Refer to these before making architectural changes.
