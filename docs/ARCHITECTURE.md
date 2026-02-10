# stream2face 架构设计文档

## 概述

stream2face 是一个实时流媒体处理系统，实现 AI 换脸和变声功能。采用多线程架构，通过环形缓冲区解耦各处理阶段。

## 系统架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         Gradio Web UI                            │
│                      (主线程，端口 7860)                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PipelineOrchestrator                          │
│                     (管道编排器)                                  │
└─────────────────────────────────────────────────────────────────┘
          │                   │                   │
          ▼                   ▼                   ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  视频处理线程     │  │  音频处理线程     │  │   输出线程        │
│  (T1, T2, T3)    │  │  (T4, T5)        │  │                  │
└──────────────────┘  └──────────────────┘  └──────────────────┘
```

### 视频处理流程

```
输入源 (webcam/rtmp/file)
    │
    ▼
[T1: 视频捕获线程]
    │
    ▼
ThreadSafeFrameBuffer (raw_frame_buf, maxsize=4)
    │
    ▼
[T2: 换脸处理线程]
    │
    ├──> FaceDetector (InsightFace buffalo_l)
    │       │
    │       ▼
    ├──> FaceSwapper (inswapper_128.onnx)
    │       │
    │       ▼
    └──> FaceEnhancer (GFPGAN, 可选)
    │
    ▼
ThreadSafeFrameBuffer (processed_frame_buf, maxsize=4)
    │
    ├──> PreviewOutput (Web UI 预览)
    │
    ▼
[T3: 视频输出线程]
    │
    ├──> VirtualCameraOutput (pyvirtualcam)
    └──> RTMPOutput (FFmpeg)
```

### 音频处理流程

```
麦克风输入 (sounddevice)
    │
    ▼
[T4: 音频捕获]
    │
    ▼
collections.deque (audio_buffer, maxlen=50)
    │
    ▼
[T5: 音频处理]
    │
    ├──> RVCEngine (rvc-python)
    │       │
    │       ├──> 音频块 → 临时 WAV 文件
    │       ├──> RVC 推理
    │       └──> 读取转换后音频
    │
    ▼
AudioPlayback (sounddevice OutputStream)
```

## 核心组件

### 1. PipelineOrchestrator (orchestrator.py)

**职责**: 中央协调器，管理所有线程和组件的生命周期

**关键方法**:
- `initialize()` - 加载模型，初始化组件
- `start()` - 启动所有工作线程
- `stop()` - 停止线程并清理资源
- `update_target_face(path)` - 动态更换目标人脸
- `update_voice_model(path, index)` - 动态更换变声模型

**线程模型**:
| 线程 | 名称 | 职责 | 运行条件 |
|------|------|------|----------|
| 主线程 | Gradio | Web UI 服务器 | 始终运行 |
| T1 | video-capture | 从输入源读取帧 | start() 后 |
| T2 | face-process | 换脸处理 | start() 后 |
| T3 | video-output | 输出到虚拟摄像头/RTMP | start() 后 |
| T4+T5 | voice-process | 音频捕获+处理+播放 | voice.enabled=true 时 |

**同步机制**:
- `threading.Event` (`_running`) - 控制线程启停
- `ThreadSafeFrameBuffer` - 线程安全的环形缓冲区
- `threading.Lock` + `threading.Condition` - 缓冲区同步

### 2. ThreadSafeFrameBuffer (utils/frame_buffer.py)

**设计目标**: 解耦生产者-消费者，避免延迟累积

**核心特性**:
```python
class ThreadSafeFrameBuffer:
    def __init__(self, maxsize=4):
        self._buffer = collections.deque(maxlen=maxsize)  # 固定大小
        self._lock = threading.Lock()
        self._not_empty = threading.Condition(self._lock)

    def put(self, item):
        # 非阻塞，满时自动丢弃最旧帧
        with self._lock:
            self._buffer.append(item)  # deque 自动 pop 最左边
            self._not_empty.notify()

    def get(self, timeout=0.1):
        # 阻塞获取，超时返回 None
        with self._lock:
            if not self._buffer:
                self._not_empty.wait(timeout)
            try:
                return self._buffer.popleft()
            except IndexError:
                return None
```

**优势**:
- 固定延迟上限: 最多 4 帧 × 33ms = 132ms (30fps)
- 自动流控: 处理速度慢时自动丢帧，不会累积延迟
- 线程安全: Lock + Condition 保证数据一致性

### 3. FaceSwapPipeline (face/pipeline.py)

**流程**:
1. **检测** (FaceDetector): InsightFace buffalo_l 模型检测人脸
2. **换脸** (FaceSwapper): inswapper_128.onnx 替换人脸区域
3. **增强** (FaceEnhancer, 可选): GFPGAN 提升画质

**跳帧优化**:
```python
self._detect_interval = 3  # 每 3 帧完整检测一次

if self._frame_count % self._detect_interval == 1:
    faces = self._detector.detect(frame)  # 完整检测
    self._last_faces = faces
else:
    faces = self._last_faces  # 复用上次结果
```

**效果**: 检测开销降低 66%，FPS 提升约 2 倍

### 4. VoiceConversionPipeline (voice/pipeline.py)

**RVC 推理流程** (受限于 rvc-python 的文件 I/O):
```python
def convert_chunk(audio_chunk: np.ndarray):
    # 1. numpy → int16 → 临时 WAV 文件
    audio_int16 = (audio_chunk * 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp_in:
        wavfile.write(tmp_in.name, 44100, audio_int16)

        # 2. RVC 推理
        self._rvc.infer_file(tmp_in.name, tmp_out.name)

        # 3. 读取结果 → float32 → numpy
        _, out_data = wavfile.read(tmp_out.name)
        return out_data.astype(np.float32) / 32767.0
```

**已知限制**:
- 文件 I/O 开销: 每次转换约 10-20ms
- 总延迟: ~150-250ms (可接受)
- 未来优化: 直接访问 RVC 内部推理接口

### 5. 输入/输出模块

**InputSource 实现**:
| 类 | 技术 | 用途 |
|----|------|------|
| WebcamSource | cv2.VideoCapture | 本地摄像头 |
| FileSource | cv2.VideoCapture | 视频文件 (支持循环) |
| RTMPSource | FFmpeg subprocess | RTMP/SRT 流输入 |

**OutputSink 实现**:
| 类 | 技术 | 用途 |
|----|------|------|
| VirtualCameraOutput | pyvirtualcam | OBS 虚拟摄像头 |
| RTMPOutput | FFmpeg subprocess | RTMP 推流 |
| PreviewOutput | JPEG 编码 | Web UI 预览 |

**FFmpeg 命令示例**:
```bash
# RTMP 输入
ffmpeg -i rtmp://... -f rawvideo -pix_fmt bgr24 -s 1280x720 pipe:1

# RTMP 输出
ffmpeg -f rawvideo -pix_fmt bgr24 -s 1280x720 -r 30 -i pipe:0 \
       -c:v libx264 -preset ultrafast -tune zerolatency \
       -f flv rtmp://...
```

## 配置系统

### config.yaml 结构

```yaml
input:
  type: webcam | rtmp | file
  webcam_index: 0
  rtmp_url: ""
  file_path: ""
  width: 1280
  height: 720
  fps: 30

face_swap:
  enabled: true
  target_face_image: ""
  enhancer_enabled: true
  det_size: 640
  swap_model: "inswapper_128.onnx"

voice:
  enabled: false
  rvc_model_path: ""
  rvc_index_path: ""
  f0_method: rmvpe
  f0_up_key: 0
  index_rate: 0.75

output:
  virtual_camera: true
  rtmp_url: ""
  width: 1280
  height: 720
  fps: 30

performance:
  gpu_id: 0
  processing_width: 640
  max_buffer_size: 4
  audio_chunk_ms: 100
```

### 配置加载流程

```python
@dataclass
class AppConfig:
    input: InputConfig
    face_swap: FaceSwapConfig
    voice: VoiceConfig
    output: OutputConfig
    performance: PerformanceConfig

config = load_config("config.yaml")
orchestrator = PipelineOrchestrator(config)
```

## 性能优化

### 1. 跳帧检测
- 人脸检测每 N 帧执行一次 (默认 N=3)
- 中间帧复用 bbox 和 landmark
- FPS 提升: 15 → 30 (RTX 3060)

### 2. GPU 显存管理
- 所有模型使用同一 GPU (`gpu_id`)
- ONNX Runtime: CUDAExecutionProvider
- PyTorch: `device=f"cuda:{gpu_id}"`
- 显存占用: ~4-6GB (含 InsightFace + RVC)

### 3. 环形缓冲
- 固定 maxsize=4，满时丢弃最旧帧
- 避免无限队列导致的延迟累积
- 延迟上限: 132ms @ 30fps

### 4. 处理分辨率
- 输入分辨率: 1280×720 (用户可配置)
- 处理分辨率: 640×640 (face_swap.det_size)
- 输出分辨率: 1280×720 (用户可配置)
- 降低处理分辨率可提升速度

## 故障恢复

### 错误处理策略

**Graceful Degradation** (优雅降级):
```python
try:
    if self._face_pipeline and self._face_pipeline.ready:
        frame = self._face_pipeline.process_frame(frame)
except Exception as e:
    logger.error("Face processing error: %s", e)
    # 直通原始帧，不中断流水线

self._processed_frame_buf.put(frame)
```

**输出容错**:
```python
for sink in self._output_sinks:
    try:
        sink.write_frame(frame)
    except Exception as e:
        logger.error("Output error: %s", e)
        # 继续处理其他 sink
```

## 扩展性

### 添加新的输入源

1. 继承 `InputSource` 基类
2. 实现 `open()`, `read_frame()`, `close()`, `get_fps()`, `get_resolution()`
3. 在 `orchestrator._create_input_source()` 中注册

### 添加新的输出目标

1. 继承 `OutputSink` 基类
2. 实现 `open()`, `write_frame()`, `close()`
3. 在 `orchestrator._create_output_sinks()` 中注册

### 添加新的处理模块

1. 创建独立的 pipeline 类 (参考 `FaceSwapPipeline`)
2. 在 `orchestrator.initialize()` 中初始化
3. 添加新的处理线程或集成到现有线程

## 安全性

### 模型文件验证

- 模型文件存放在 `stream2face/models/` (gitignored)
- 不验证模型文件 hash (用户自行下载)
- InsightFace 模型由库自动下载
- inswapper_128.onnx 需手动下载

### 输入验证

- 文件路径: `Path(path).exists()` 检查
- RTMP URL: FFmpeg 自动验证
- 配置值: dataclass 类型检查

### 资源限制

- 环形缓冲固定大小 (防止内存泄漏)
- 线程数量固定 (5 + 主线程)
- 音频块最多缓存 50 个 (约 5 秒)

## 依赖关系

### 核心依赖

```
numpy
opencv-python-headless
insightface (→ onnxruntime-gpu)
torch + torchaudio
pyvirtualcam
sounddevice
gradio
pyyaml
```

### 可选依赖

```
rvc-python (变声功能)
```

### 系统依赖

```
FFmpeg (RTMP I/O)
CUDA Toolkit (GPU 加速)
OBS Studio (虚拟摄像头后端)
```

## 部署建议

### 开发环境
- Python 3.11 虚拟环境
- NVIDIA GPU (RTX 3060+)
- Windows 10/11

### 生产环境
- 固定 GPU ID (`performance.gpu_id`)
- 禁用不必要的增强 (`face_swap.enhancer_enabled: false`)
- 降低处理分辨率 (`performance.processing_width: 512`)
- 使用 RTMP 推流而非虚拟摄像头 (更稳定)

### 性能监控

- FPS 计数器: `orchestrator.fps`
- 缓冲区大小: `buffer.size`
- GPU 显存: `torch.cuda.memory_allocated()`
