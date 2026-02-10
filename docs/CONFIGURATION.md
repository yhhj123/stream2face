# stream2face 配置指南

## 配置文件位置

默认配置文件: `config.yaml`

可通过环境变量或命令行参数指定:
```bash
# 环境变量
export STREAM2FACE_CONFIG=/path/to/custom.yaml
python run.py

# 或在代码中
config = load_config("custom.yaml")
```

## 完整配置示例

```yaml
# config.yaml

# 输入源配置
input:
  type: webcam              # webcam | rtmp | file
  webcam_index: 0           # 摄像头设备索引
  rtmp_url: ""              # RTMP 流地址 (type=rtmp 时使用)
  file_path: ""             # 视频文件路径 (type=file 时使用)
  width: 1280               # 输入分辨率宽度
  height: 720               # 输入分辨率高度
  fps: 30                   # 输入帧率

# 换脸配置
face_swap:
  enabled: true                           # 启用换脸功能
  target_face_image: ""                   # 目标人脸图片路径
  enhancer_enabled: true                  # 启用 GFPGAN 面部增强
  det_size: 640                           # 人脸检测分辨率 (640/1280)
  swap_model: "inswapper_128.onnx"        # 换脸模型文件名

# 变声配置
voice:
  enabled: false                          # 启用变声功能
  rvc_model_path: ""                      # RVC 模型路径 (.pth)
  rvc_index_path: ""                      # RVC 索引文件路径 (.index)
  f0_method: rmvpe                        # 音高提取方法 (rmvpe/harvest/crepe)
  f0_up_key: 0                            # 音高偏移 (半音, -12 到 12)
  index_rate: 0.75                        # 索引特征比率 (0-1)

# 输出配置
output:
  virtual_camera: true      # 启用虚拟摄像头输出
  rtmp_url: ""              # RTMP 推流地址
  width: 1280               # 输出分辨率宽度
  height: 720               # 输出分辨率高度
  fps: 30                   # 输出帧率

# 性能配置
performance:
  gpu_id: 0                 # GPU 设备 ID (-1 = CPU)
  processing_width: 640     # 内部处理分辨率
  max_buffer_size: 4        # 帧缓冲区大小
  audio_chunk_ms: 100       # 音频块时长 (毫秒)
```

## 配置项详解

### input (输入源)

#### type
输入源类型。

**可选值**:
- `webcam` - 本地摄像头
- `rtmp` - RTMP/SRT 网络流
- `file` - 本地视频文件

**示例**:
```yaml
input:
  type: webcam
  webcam_index: 0
```

```yaml
input:
  type: rtmp
  rtmp_url: "rtmp://live.example.com/app/stream_key"
  width: 1920
  height: 1080
```

```yaml
input:
  type: file
  file_path: "/path/to/video.mp4"
```

#### webcam_index
摄像头设备索引 (仅 type=webcam 时使用)。

**默认**: `0` (第一个摄像头)

**查找可用摄像头**:
```python
import cv2
for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f"Camera {i}: available")
        cap.release()
```

#### rtmp_url
RTMP/SRT 流地址 (仅 type=rtmp 时使用)。

**格式**:
- RTMP: `rtmp://server/app/stream_key`
- SRT: `srt://server:port?streamid=xxx`

**示例**:
```yaml
rtmp_url: "rtmp://live.twitch.tv/app/live_xxxxx"
rtmp_url: "srt://192.168.1.100:9000"
```

#### file_path
视频文件路径 (仅 type=file 时使用)。

**支持格式**: MP4, AVI, MOV, MKV 等 (FFmpeg 支持的格式)

**示例**:
```yaml
file_path: "C:/Videos/input.mp4"
file_path: "/home/user/videos/test.mov"
```

#### width / height / fps
输入分辨率和帧率。

**推荐值**:
- **720p**: `1280x720 @ 30fps` (平衡性能和质量)
- **1080p**: `1920x1080 @ 30fps` (高质量，需要强GPU)
- **480p**: `640x480 @ 30fps` (低性能设备)

**注意**:
- 实际分辨率取决于输入源能力
- 过高的分辨率会降低 FPS
- 文件输入会自动使用原始 FPS

### face_swap (换脸)

#### enabled
启用或禁用换脸功能。

**默认**: `true`

**使用场景**:
- `false`: 仅用于视频转发或变声，不换脸

#### target_face_image
目标人脸图片路径。

**要求**:
- 清晰的正面照
- 分辨率 ≥512px
- 良好光照
- 单人照片

**示例**:
```yaml
target_face_image: "faces/target.jpg"
target_face_image: "C:/Users/admin/Pictures/face.png"
```

**最佳实践**:
```yaml
# 使用绝对路径或相对于项目根目录
target_face_image: "stream2face/models/faces/celebrity.jpg"
```

#### enhancer_enabled
启用 GFPGAN 面部增强。

**默认**: `true`

**效果**:
- ✅ 提升换脸后的画质
- ✅ 减少模糊和伪影
- ❌ 降低约 30-50% FPS
- ❌ 增加 ~1GB GPU 显存占用

**建议**:
- 高性能 GPU: 启用
- 低端 GPU: 禁用
- 追求速度: 禁用

**前提**:
需要 `GFPGANv1.4.onnx` 模型文件。

#### det_size
人脸检测分辨率。

**可选值**: `640`, `1280`

**对比**:
| det_size | 速度 | 小脸检测 | 显存 |
|----------|------|----------|------|
| 640 | 快 | 一般 | ~2GB |
| 1280 | 慢 | 好 | ~4GB |

**建议**:
- 近距离/大脸: `640`
- 远距离/小脸: `1280`

#### swap_model
换脸模型文件名。

**默认**: `"inswapper_128.onnx"`

**位置**: `stream2face/models/inswapper_128.onnx`

**其他模型** (未来支持):
- `inswapper_256.onnx` (更高质量)

### voice (变声)

#### enabled
启用或禁用变声功能。

**默认**: `false`

**注意**:
- 需要 RVC 模型文件
- 增加 150-250ms 音频延迟
- 需要额外 GPU 显存 (~2GB)

#### rvc_model_path / rvc_index_path
RVC 模型文件路径。

**文件类型**:
- `.pth` - 模型权重 (必需)
- `.index` - 索引文件 (可选，提升质量)

**示例**:
```yaml
voice:
  rvc_model_path: "stream2face/models/rvc/voice_model.pth"
  rvc_index_path: "stream2face/models/rvc/voice_model.index"
```

**获取模型**:
1. 训练自己的 RVC 模型
2. 下载社区模型
3. 使用预训练模型

#### f0_method
音高提取方法。

**可选值**:
| 方法 | 速度 | 质量 | 建议 |
|------|------|------|------|
| `harvest` | 快 | 中 | CPU/低端GPU |
| `rmvpe` | 中 | 高 | **推荐** |
| `crepe` | 慢 | 最高 | 高端GPU |

**示例**:
```yaml
voice:
  f0_method: rmvpe  # 平衡质量和速度
```

#### f0_up_key
音高偏移 (变调)。

**范围**: `-12` 到 `12` (半音)

**示例**:
- `0`: 不变调
- `2`: 升高 2 个半音 (约女声 → 童声)
- `-2`: 降低 2 个半音 (约女声 → 男声)
- `12`: 升高 1 个八度

**调试**:
```yaml
# 男声 → 女声
f0_up_key: 12

# 女声 → 男声
f0_up_key: -12
```

#### index_rate
索引特征比率。

**范围**: `0.0` 到 `1.0`

**含义**:
- `0.0`: 完全使用训练数据 (可能失真)
- `1.0`: 完全使用索引特征 (更接近目标)
- `0.75`: 推荐平衡值

**调试**:
- 声音过于失真: 增大到 `0.9`
- 声音不够像目标: 减小到 `0.5`

### output (输出)

#### virtual_camera
启用虚拟摄像头输出。

**默认**: `true`

**前提**:
- Windows: OBS Studio 26.0+ 或 Unity Capture
- Linux: v4l2loopback
- macOS: OBS Virtual Camera

**使用**:
1. 启动 stream2face
2. OBS 中添加 "Video Capture Device"
3. 选择 "OBS Virtual Camera"

#### rtmp_url
RTMP 推流地址。

**用途**:
- 直播推流 (Twitch, YouTube, etc.)
- 流媒体服务器

**格式**:
```yaml
# Twitch
rtmp_url: "rtmp://live.twitch.tv/app/live_xxxxx"

# YouTube
rtmp_url: "rtmp://a.rtmp.youtube.com/live2/xxxx-xxxx-xxxx-xxxx"

# 自建服务器
rtmp_url: "rtmp://192.168.1.100/live/stream"
```

**测试**:
```bash
# 使用 FFplay 验证推流
ffplay rtmp://your-stream-url
```

#### width / height / fps
输出分辨率和帧率。

**建议**:
- 与输入分辨率保持一致
- 或根据输出目标调整 (如直播平台要求)

**示例**:
```yaml
# Twitch 推荐
output:
  width: 1920
  height: 1080
  fps: 60

# YouTube 推荐
output:
  width: 1920
  height: 1080
  fps: 30
```

### performance (性能)

#### gpu_id
GPU 设备 ID。

**可选值**:
- `0`, `1`, `2`... - GPU 设备索引
- `-1` - 使用 CPU (非常慢)

**查看可用 GPU**:
```python
import torch
for i in range(torch.cuda.device_count()):
    print(f"GPU {i}: {torch.cuda.get_device_name(i)}")
```

**多 GPU 使用**:
```yaml
# 使用第二块 GPU
performance:
  gpu_id: 1
```

#### processing_width
内部处理分辨率。

**默认**: `640`

**含义**:
- 帧缩放到此分辨率进行换脸处理
- 然后缩放回输出分辨率

**性能影响**:
| processing_width | FPS | 质量 |
|------------------|-----|------|
| 512 | 高 | 中 |
| 640 | 中 | 高 |
| 1280 | 低 | 最高 |

**建议**:
- RTX 3060: `640`
- RTX 4070+: `640` 或 `1280`
- RTX 3050: `512`

#### max_buffer_size
帧缓冲区大小。

**默认**: `4`

**含义**:
- 每个缓冲区最多保存 N 帧
- 满时自动丢弃最旧帧

**延迟计算**:
```
最大延迟 = max_buffer_size / fps
例如: 4 帧 / 30 fps = 133ms
```

**调整**:
- 减小 (2-3): 降低延迟，可能丢帧
- 增大 (6-8): 减少丢帧，增加延迟

#### audio_chunk_ms
音频块时长 (毫秒)。

**默认**: `100` (0.1 秒)

**性能影响**:
| 值 | 延迟 | 质量 | CPU |
|----|------|------|-----|
| 50 | 低 | 略降 | 高 |
| 100 | 中 | 好 | 中 |
| 200 | 高 | 最好 | 低 |

**建议**:
- 实时对话: `50-100`
- 录制/直播: `100-200`

## 使用场景配置

### 场景1: 本地摄像头换脸直播

```yaml
input:
  type: webcam
  webcam_index: 0
  width: 1920
  height: 1080
  fps: 30

face_swap:
  enabled: true
  target_face_image: "faces/streamer.jpg"
  enhancer_enabled: true
  det_size: 640

voice:
  enabled: false

output:
  virtual_camera: true
  rtmp_url: "rtmp://live.twitch.tv/app/your_stream_key"
  width: 1920
  height: 1080
  fps: 30

performance:
  gpu_id: 0
  processing_width: 640
  max_buffer_size: 4
```

### 场景2: 视频文件换脸处理

```yaml
input:
  type: file
  file_path: "input/video.mp4"

face_swap:
  enabled: true
  target_face_image: "faces/actor.jpg"
  enhancer_enabled: true

output:
  virtual_camera: false
  rtmp_url: ""  # 可输出到虚拟摄像头后用 OBS 录制

performance:
  processing_width: 1280  # 高质量处理
```

### 场景3: RTMP 流转发 + 换脸

```yaml
input:
  type: rtmp
  rtmp_url: "rtmp://source.server/live/input"
  width: 1280
  height: 720

face_swap:
  enabled: true
  enhancer_enabled: false  # 节省性能

output:
  rtmp_url: "rtmp://dest.server/live/output"
  width: 1280
  height: 720

performance:
  processing_width: 512  # 快速处理
  max_buffer_size: 2     # 低延迟
```

### 场景4: 换脸 + 变声

```yaml
input:
  type: webcam

face_swap:
  enabled: true
  target_face_image: "faces/vtuber.jpg"

voice:
  enabled: true
  rvc_model_path: "models/rvc/voice.pth"
  rvc_index_path: "models/rvc/voice.index"
  f0_method: rmvpe
  f0_up_key: 0

output:
  virtual_camera: true

performance:
  gpu_id: 0
  audio_chunk_ms: 100
```

## 环境变量

可通过环境变量覆盖配置:

```bash
# Windows (PowerShell)
$env:STREAM2FACE_GPU_ID="1"
$env:STREAM2FACE_INPUT_TYPE="rtmp"
python run.py

# Linux/Mac
export STREAM2FACE_GPU_ID=1
export STREAM2FACE_INPUT_TYPE=rtmp
python run.py
```

**支持的环境变量**:
- `STREAM2FACE_CONFIG` - 配置文件路径
- `STREAM2FACE_GPU_ID` - GPU ID
- `STREAM2FACE_MODELS_DIR` - 模型目录路径

## 配置验证

验证配置文件:

```python
from stream2face.config import load_config

config = load_config("config.yaml")
print(f"Input: {config.input.type}")
print(f"GPU: {config.performance.gpu_id}")
print(f"Face swap: {config.face_swap.enabled}")
```

检查模型文件:

```python
from stream2face.utils.model_manager import get_required_models

for model in get_required_models():
    status = "✓" if model["exists"] else "✗"
    print(f"{status} {model['name']}: {model['path']}")
```
