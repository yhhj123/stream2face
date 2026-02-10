# stream2face API 文档

## 配置 API (config.py)

### AppConfig

主配置类，包含所有子配置。

```python
from stream2face.config import AppConfig, load_config

# 加载配置
config = load_config("config.yaml")

# 访问配置
print(config.input.type)  # "webcam"
print(config.face_swap.enabled)  # True
print(config.performance.gpu_id)  # 0

# 获取模型目录
models_dir = config.models_dir  # Path("stream2face/models")
```

**字段**:
- `input: InputConfig` - 输入源配置
- `face_swap: FaceSwapConfig` - 换脸配置
- `voice: VoiceConfig` - 变声配置
- `output: OutputConfig` - 输出配置
- `performance: PerformanceConfig` - 性能配置

### InputConfig

```python
@dataclass
class InputConfig:
    type: str = "webcam"          # "webcam" | "rtmp" | "file"
    webcam_index: int = 0         # 摄像头索引
    rtmp_url: str = ""            # RTMP 流地址
    file_path: str = ""           # 视频文件路径
    width: int = 1280             # 输入宽度
    height: int = 720             # 输入高度
    fps: int = 30                 # 输入帧率
```

### FaceSwapConfig

```python
@dataclass
class FaceSwapConfig:
    enabled: bool = True                    # 启用换脸
    target_face_image: str = ""             # 目标人脸图片路径
    enhancer_enabled: bool = True           # 启用 GFPGAN 增强
    det_size: int = 640                     # 检测分辨率
    swap_model: str = "inswapper_128.onnx"  # 换脸模型文件名
```

### VoiceConfig

```python
@dataclass
class VoiceConfig:
    enabled: bool = False          # 启用变声
    rvc_model_path: str = ""       # RVC 模型路径 (.pth)
    rvc_index_path: str = ""       # RVC 索引文件路径 (.index)
    f0_method: str = "rmvpe"       # 音高提取方法
    f0_up_key: int = 0             # 音高偏移 (半音)
    index_rate: float = 0.75       # 索引特征比率
```

### OutputConfig

```python
@dataclass
class OutputConfig:
    virtual_camera: bool = True    # 启用虚拟摄像头
    rtmp_url: str = ""             # RTMP 输出地址
    width: int = 1280              # 输出宽度
    height: int = 720              # 输出高度
    fps: int = 30                  # 输出帧率
```

### PerformanceConfig

```python
@dataclass
class PerformanceConfig:
    gpu_id: int = 0                # GPU 设备 ID
    processing_width: int = 640    # 处理分辨率
    max_buffer_size: int = 4       # 缓冲区大小
    audio_chunk_ms: int = 100      # 音频块时长 (毫秒)
```

---

## 编排器 API (orchestrator.py)

### PipelineOrchestrator

中央管道编排器。

```python
from stream2face.orchestrator import PipelineOrchestrator
from stream2face.config import load_config

# 创建编排器
config = load_config()
orch = PipelineOrchestrator(config)

# 初始化 (加载模型)
orch.initialize()

# 启动流水线
orch.start()

# 检查状态
print(orch.status)      # "running" | "stopped" | "error"
print(orch.fps)         # 当前 FPS
print(orch.is_running)  # True/False

# 动态更换目标人脸
success = orch.update_target_face("path/to/face.jpg")

# 动态加载变声模型
success = orch.update_voice_model(
    model_path="models/rvc/voice.pth",
    index_path="models/rvc/voice.index"
)

# 停止流水线
orch.stop()

# 获取预览帧
preview_rgb = orch.preview.get_rgb()  # numpy array (RGB)
preview_jpeg = orch.preview.get_jpeg()  # bytes
```

**方法**:

#### `__init__(config: AppConfig)`
创建编排器实例。

#### `initialize() -> None`
加载所有模型，准备处理流水线。必须在 `start()` 之前调用。

#### `start() -> None`
启动所有工作线程。如果初始化失败，`error` 属性包含错误信息。

#### `stop() -> None`
停止所有线程并清理资源。

#### `update_target_face(image_path: str) -> bool`
动态更换换脸的目标人脸。

**参数**:
- `image_path`: 包含目标人脸的图片路径

**返回**: 成功返回 `True`，失败返回 `False` (无人脸检测到)

#### `update_voice_model(model_path: str, index_path: str = "") -> bool`
动态加载新的变声模型。

**参数**:
- `model_path`: RVC 模型文件路径 (.pth)
- `index_path`: 可选的索引文件路径 (.index)

**返回**: 成功返回 `True`

**属性**:

- `status: str` - 当前状态 ("stopped" | "running" | "error")
- `error: str | None` - 错误信息
- `fps: float` - 当前 FPS
- `is_running: bool` - 是否正在运行
- `preview: PreviewOutput` - 预览输出对象

---

## 换脸 API (face/)

### FaceDetector

人脸检测器 (InsightFace)。

```python
from stream2face.face.detector import FaceDetector
import cv2

detector = FaceDetector(det_size=640, gpu_id=0)
detector.load()

frame = cv2.imread("image.jpg")
faces = detector.detect(frame)  # list[Face]

# 获取最大人脸
best_face = detector.get_best_face(frame)

# 计算人脸相似度
similarity = FaceDetector.compute_similarity(face1, face2)  # 0-1
```

**方法**:

#### `__init__(det_size: int = 640, gpu_id: int = 0)`
创建检测器。

#### `load() -> None`
加载 InsightFace buffalo_l 模型。

#### `detect(frame: np.ndarray) -> list[Face]`
检测帧中的所有人脸。

**参数**:
- `frame`: BGR 图像 (H, W, 3)

**返回**: Face 对象列表

#### `get_best_face(frame: np.ndarray) -> Face | None`
返回面积最大的人脸。

#### `compute_similarity(face1: Face, face2: Face) -> float` (静态方法)
计算两个人脸的余弦相似度。

**返回**: 0-1 之间的浮点数

### FaceSwapper

换脸模型。

```python
from stream2face.face.swapper import FaceSwapper

swapper = FaceSwapper(model_name="inswapper_128.onnx", gpu_id=0)
swapper.load()

# 设置源人脸 (要粘贴的人脸)
swapper.set_source_face(source_face)

# 换脸
result = swapper.swap(frame, target_face)

# 批量换脸
result = swapper.swap_all(frame, [face1, face2, face3])
```

**方法**:

#### `__init__(model_name: str = "inswapper_128.onnx", gpu_id: int = 0)`

#### `load() -> None`
加载 inswapper 模型。

#### `set_source_face(face: Face) -> None`
设置源人脸 (用于替换目标)。

#### `swap(frame: np.ndarray, target_face: Face) -> np.ndarray`
将 target_face 替换为 source_face。

**返回**: 换脸后的帧

#### `swap_all(frame: np.ndarray, target_faces: list[Face]) -> np.ndarray`
批量换脸。

**属性**:
- `has_source_face: bool` - 是否已设置源人脸

### FaceEnhancer

GFPGAN 面部增强。

```python
from stream2face.face.enhancer import FaceEnhancer

enhancer = FaceEnhancer(gpu_id=0)
enhancer.load()

if enhancer.available:
    result = enhancer.enhance(frame, face.bbox)
```

**方法**:

#### `__init__(gpu_id: int = 0)`

#### `load() -> None`
加载 GFPGAN 模型 (如果存在)。

#### `enhance(frame: np.ndarray, bbox: np.ndarray) -> np.ndarray`
增强人脸区域。

**参数**:
- `frame`: BGR 图像
- `bbox`: [x1, y1, x2, y2]

**返回**: 增强后的帧

**属性**:
- `available: bool` - 模型是否可用

### FaceSwapPipeline

完整换脸流水线。

```python
from stream2face.face.pipeline import FaceSwapPipeline
from stream2face.config import load_config

config = load_config()
pipeline = FaceSwapPipeline(config)
pipeline.load()

# 设置目标人脸
success = pipeline.set_target_face("target.jpg")

# 处理帧
if pipeline.ready:
    result = pipeline.process_frame(frame)
```

**方法**:

#### `__init__(config: AppConfig)`

#### `load() -> None`
加载所有模型 (detector, swapper, enhancer)。

#### `set_target_face(image_path: str) -> bool`
从图片加载目标人脸。

#### `process_frame(frame: np.ndarray) -> np.ndarray`
完整流水线: 检测 → 换脸 → 增强。

**属性**:
- `ready: bool` - 是否有源人脸且准备好处理

---

## 变声 API (voice/)

### AudioCapture

音频捕获。

```python
from stream2face.voice.audio_io import AudioCapture

capture = AudioCapture(
    device_index=None,      # None = 默认设备
    sample_rate=44100,
    chunk_duration_ms=100,
    channels=1
)

capture.start()

while True:
    chunk = capture.read_chunk()  # np.ndarray | None
    if chunk is not None:
        # 处理音频块
        pass

capture.stop()
```

**方法**:

#### `__init__(device_index=None, sample_rate=44100, chunk_duration_ms=100, channels=1)`

#### `start() -> None`
开始音频捕获。

#### `read_chunk() -> np.ndarray | None`
读取下一个音频块 (非阻塞)。

**返回**: float32 numpy 数组或 None

#### `stop() -> None`
停止捕获。

**属性**:
- `sample_rate: int`

### AudioPlayback

音频播放。

```python
from stream2face.voice.audio_io import AudioPlayback

playback = AudioPlayback(
    device_index=None,
    sample_rate=44100,
    channels=1
)

playback.start()

# 写入音频块
playback.write_chunk(audio_chunk)

playback.stop()
```

**方法**:

#### `__init__(device_index=None, sample_rate=44100, channels=1, chunk_duration_ms=100)`

#### `start() -> None`

#### `write_chunk(audio: np.ndarray) -> None`
队列音频块用于播放。

#### `stop() -> None`

### RVCEngine

RVC 变声引擎。

```python
from stream2face.voice.rvc_engine import RVCEngine

engine = RVCEngine(gpu_id=0)

success = engine.load_model(
    model_path="models/rvc/voice.pth",
    index_path="models/rvc/voice.index",
    f0_method="rmvpe",
    f0_up_key=0,
    index_rate=0.75
)

if engine.loaded:
    converted = engine.convert_chunk(audio_chunk, sample_rate=44100)
```

**方法**:

#### `__init__(gpu_id: int = 0)`

#### `load_model(...) -> bool`
加载 RVC 模型。

**参数**:
- `model_path`: .pth 文件路径
- `index_path`: .index 文件路径 (可选)
- `f0_method`: "rmvpe" | "harvest" | "crepe"
- `f0_up_key`: 音高偏移 (半音)
- `index_rate`: 索引特征比率 (0-1)

**返回**: 成功返回 True

#### `convert_chunk(audio_chunk: np.ndarray, sample_rate: int = 44100) -> np.ndarray`
转换音频块。

**属性**:
- `loaded: bool`

### VoiceConversionPipeline

变声流水线。

```python
from stream2face.voice.pipeline import VoiceConversionPipeline
from stream2face.config import load_config

config = load_config()
pipeline = VoiceConversionPipeline(config)

pipeline.load_model("models/rvc/voice.pth", "models/rvc/voice.index")

if pipeline.ready:
    pipeline.start()
    pipeline.process_loop()  # 阻塞
```

**方法**:

#### `__init__(config: AppConfig)`

#### `load_model(model_path: str, index_path: str = "") -> bool`

#### `start() -> None`
启动音频 I/O。

#### `stop() -> None`
停止音频 I/O。

#### `process_loop() -> None`
主处理循环 (阻塞)。应在独立线程中运行。

**属性**:
- `ready: bool`

---

## 输入/输出 API

### InputSource (抽象基类)

```python
from stream2face.input.base import InputSource

class CustomSource(InputSource):
    def open(self) -> None:
        # 打开输入源
        pass

    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        # 读取帧
        return True, frame

    def close(self) -> None:
        # 关闭
        pass

    def get_fps(self) -> float:
        return 30.0

    def get_resolution(self) -> tuple[int, int]:
        return 1280, 720

    @property
    def is_open(self) -> bool:
        return self._opened
```

### WebcamSource

```python
from stream2face.input.webcam import WebcamSource

source = WebcamSource(index=0, width=1280, height=720, fps=30)
source.open()

while source.is_open:
    ok, frame = source.read_frame()
    if ok:
        # 处理帧
        pass

source.close()
```

### FileSource

```python
from stream2face.input.file import FileSource

source = FileSource(file_path="video.mp4", loop=True)
source.open()

# 文件自动按原始 FPS 播放
```

### RTMPSource

```python
from stream2face.input.rtmp import RTMPSource

source = RTMPSource(
    url="rtmp://example.com/live/stream",
    width=1280,
    height=720,
    fps=30
)
source.open()
```

### OutputSink (抽象基类)

```python
from stream2face.output.base import OutputSink

class CustomSink(OutputSink):
    def open(self, width: int, height: int, fps: float) -> None:
        pass

    def write_frame(self, frame: np.ndarray) -> None:
        pass

    def close(self) -> None:
        pass

    @property
    def is_open(self) -> bool:
        return self._opened
```

### VirtualCameraOutput

```python
from stream2face.output.virtual_camera import VirtualCameraOutput

output = VirtualCameraOutput()
output.open(width=1280, height=720, fps=30)

output.write_frame(frame)  # BGR frame

output.close()
```

### RTMPOutput

```python
from stream2face.output.rtmp_output import RTMPOutput

output = RTMPOutput(rtmp_url="rtmp://example.com/live/stream")
output.open(width=1280, height=720, fps=30)

output.write_frame(frame)

output.close()
```

### PreviewOutput

```python
from stream2face.output.preview import PreviewOutput

preview = PreviewOutput()

# 更新预览
preview.update(frame)

# 获取帧
rgb_frame = preview.get_rgb()      # np.ndarray (RGB)
bgr_frame = preview.get_frame()    # np.ndarray (BGR)
jpeg_bytes = preview.get_jpeg(quality=80)  # bytes
```

---

## 工具 API (utils/)

### ThreadSafeFrameBuffer

```python
from stream2face.utils.frame_buffer import ThreadSafeFrameBuffer

buffer = ThreadSafeFrameBuffer(maxsize=4)

# 生产者
buffer.put(frame)

# 消费者
frame = buffer.get(timeout=0.1)  # 返回 frame 或 None

# 查看最新帧 (不移除)
frame = buffer.peek()

# 清空
buffer.clear()

# 属性
print(buffer.size)   # 当前大小
print(buffer.empty)  # 是否为空
```

### FPSCounter

```python
from stream2face.utils.timer import FPSCounter

counter = FPSCounter(window_size=30)

while True:
    # 处理帧
    counter.tick()
    print(f"FPS: {counter.fps:.1f}")
```

### GPU 工具

```python
from stream2face.utils.gpu import (
    get_onnx_providers,
    get_gpu_info,
    log_gpu_status
)

# 获取 ONNX Runtime providers
providers = get_onnx_providers(gpu_id=0)
# [("CUDAExecutionProvider", {"device_id": "0"}), "CPUExecutionProvider"]

# GPU 信息
info = get_gpu_info()
# {"name": "RTX 4070", "total_memory_mb": 12288, "cuda_version": "12.1"}

# 记录 GPU 状态
log_gpu_status()
```

### 模型管理

```python
from stream2face.utils.model_manager import (
    ensure_models_dir,
    get_model_path,
    check_model_exists,
    list_rvc_models,
    get_required_models
)

# 确保模型目录存在
models_dir = ensure_models_dir()

# 获取模型路径
path = get_model_path("inswapper_128.onnx")

# 检查模型是否存在
exists = check_model_exists("buffalo_l")

# 列出 RVC 模型
models = list_rvc_models()  # ["voice1", "voice2"]

# 获取必需模型及状态
required = get_required_models()
# [{"name": "buffalo_l", "path": "...", "exists": True}, ...]
```
