# stream2face 故障排查指南

## 安装问题

### Python 版本不兼容

**症状**:
```
ERROR: Package 'insightface' requires a different Python: 3.13 not in '>=3.10,<3.12'
```

**解决**:
```bash
# 检查 Python 版本
python --version

# 安装 Python 3.11
winget install Python.Python.3.11

# 使用正确版本创建虚拟环境
py -3.11 -m venv .venv
# 或
uv venv .venv --python 3.11
```

### CUDA 未找到

**症状**:
```python
>>> import torch
>>> torch.cuda.is_available()
False
```

**解决**:

1. 检查 NVIDIA 驱动:
```bash
nvidia-smi
```

2. 安装 CUDA Toolkit:
```bash
# 访问 https://developer.nvidia.com/cuda-downloads
# 下载并安装 CUDA 11.8 或 12.1
```

3. 安装 GPU 版本 PyTorch:
```bash
# CUDA 11.8
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# CUDA 12.1
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### onnxruntime-gpu 安装失败

**症状**:
```
ERROR: Could not find a version that satisfies the requirement onnxruntime-gpu
```

**解决**:
```bash
# 先安装 CPU 版本测试
pip install onnxruntime

# 确认 CUDA 版本后安装 GPU 版本
pip install onnxruntime-gpu
```

### insightface 安装需要 C++ 编译器

**症状**:
```
error: Microsoft Visual C++ 14.0 or greater is required
```

**解决**:

1. 安装 Microsoft C++ Build Tools:
   - 访问: https://visualstudio.microsoft.com/downloads/
   - 下载 "Build Tools for Visual Studio 2022"
   - 勾选 "Desktop development with C++"

2. 或使用预编译 wheel:
```bash
pip install insightface --find-links https://github.com/deepinsight/insightface/releases
```

---

## 模型问题

### buffalo_l 模型下载失败

**症状**:
```
RuntimeError: buffalo_l model not found
```

**解决**:

1. 手动下载:
```bash
# 访问 InsightFace 模型库
# https://github.com/deepinsight/insightface/tree/master/model_zoo

# 或使用下载脚本
python scripts/download_models.py
```

2. 指定模型路径:
```python
# 在 config.yaml 中
# 或使用环境变量
export INSIGHTFACE_ROOT="/path/to/models"
```

### inswapper_128.onnx 未找到

**症状**:
```
FileNotFoundError: inswapper_128.onnx not found
```

**解决**:

1. 手动下载模型:
   - 访问: https://github.com/deepinsight/insightface/issues/2278
   - 下载 `inswapper_128.onnx`
   - 放到 `stream2face/models/inswapper_128.onnx`

2. 验证路径:
```python
from stream2face.utils.model_manager import check_model_exists
print(check_model_exists("inswapper_128.onnx"))  # 应返回 True
```

### GFPGAN 模型缺失

**症状**:
```
WARNING: GFPGAN model not found. Face enhancement disabled.
```

**解决**:

这是正常警告，不影响换脸功能。如需启用增强:

1. 下载 GFPGAN ONNX 模型
2. 放到 `stream2face/models/GFPGANv1.4.onnx`
3. 或在配置中禁用:
```yaml
face_swap:
  enhancer_enabled: false
```

---

## 运行时问题

### 虚拟摄像头创建失败

**症状**:
```
RuntimeError: Failed to create virtual camera
```

**解决**:

1. 安装 OBS Studio (26.0+):
```bash
winget install OBSProject.OBSStudio
```

2. 启动 OBS 一次以初始化虚拟摄像头

3. 关闭 OBS，然后启动 stream2face

4. 如果仍失败，安装 Unity Capture:
```bash
# 下载 https://github.com/schellingb/UnityCapture/releases
# 运行 Install.bat
```

### OBS 中看不到虚拟摄像头

**症状**:
OBS "Video Capture Device" 列表中没有虚拟摄像头

**解决**:

1. 确认 stream2face 正在运行
2. OBS 中添加 "Video Capture Device" 源
3. 选择 "OBS Virtual Camera" 或 "Unity Video Capture"
4. 如果还是看不到，重启 OBS

### 摄像头打开失败

**症状**:
```
RuntimeError: Failed to open webcam 0
```

**解决**:

1. 检查摄像头是否被占用:
```bash
# 关闭其他使用摄像头的程序 (Zoom, Teams, etc.)
```

2. 尝试不同索引:
```yaml
input:
  webcam_index: 1  # 或 2, 3...
```

3. 列出可用摄像头:
```python
import cv2
for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f"Camera {i} available")
        cap.release()
```

### RTMP 流连接失败

**症状**:
```
ERROR: Failed to open input: rtmp://...
```

**解决**:

1. 检查 FFmpeg 是否安装:
```bash
ffmpeg -version
```

2. 测试 RTMP URL:
```bash
ffplay rtmp://example.com/live/stream
```

3. 检查防火墙:
   - 允许 stream2face 和 FFmpeg 访问网络
   - 允许 RTMP 端口 (默认 1935)

4. 验证 URL 格式:
```
rtmp://server/app/stream_key
```

---

## 性能问题

### FPS 过低 (<15)

**可能原因**:
1. GPU 未被使用
2. 分辨率过高
3. 增强功能占用过多资源

**解决**:

1. 验证 GPU 使用:
```python
import torch
print(torch.cuda.is_available())
print(torch.cuda.get_device_name(0))
```

2. 降低分辨率:
```yaml
performance:
  processing_width: 512  # 从 640 降低
input:
  width: 640             # 从 1280 降低
  height: 480            # 从 720 降低
```

3. 禁用增强:
```yaml
face_swap:
  enhancer_enabled: false
```

4. 增大跳帧间隔:
```python
# 在 face/pipeline.py 中
self._detect_interval = 5  # 从 3 增大
```

### GPU 显存不足

**症状**:
```
RuntimeError: CUDA out of memory
```

**解决**:

1. 降低分辨率 (见上)

2. 只加载必要模型:
```yaml
face_swap:
  enhancer_enabled: false  # 禁用 GFPGAN
voice:
  enabled: false           # 如不需要变声
```

3. 清理 GPU 缓存:
```python
import torch
torch.cuda.empty_cache()
```

4. 使用 CPU (最后手段):
```yaml
performance:
  gpu_id: -1  # 使用 CPU
```

### 音频延迟大

**症状**:
音频滞后视频 >300ms

**解决**:

1. 减小音频块大小:
```yaml
performance:
  audio_chunk_ms: 50  # 从 100 降低
```

2. 使用更快的 f0 方法:
```yaml
voice:
  f0_method: harvest  # 比 rmvpe 快但质量略低
```

3. 禁用 RVC index:
```yaml
voice:
  rvc_index_path: ""
  index_rate: 0
```

---

## 换脸质量问题

### 检测不到人脸

**症状**:
画面没有换脸效果

**解决**:

1. 检查光照:
   - 确保脸部有充足光照
   - 避免强逆光

2. 调整检测分辨率:
```yaml
face_swap:
  det_size: 1280  # 从 640 增大
```

3. 确认目标人脸已加载:
   - 在 Web UI 中上传清晰的正面照

4. 检查日志:
```python
# 启用调试日志查看检测结果
logging.basicConfig(level=logging.DEBUG)
```

### 换脸结果模糊

**解决**:

1. 启用增强:
```yaml
face_swap:
  enhancer_enabled: true
```

2. 提高输入分辨率:
```yaml
input:
  width: 1920
  height: 1080
```

3. 使用高质量目标人脸图片:
   - 分辨率 >512px
   - 正面清晰照片
   - 良好光照

### 人脸边缘不自然

**原因**:
inswapper 模型的固有限制

**缓解**:

1. 启用 GFPGAN 增强
2. 使用相似肤色的目标人脸
3. 调整处理分辨率

---

## 变声问题

### RVC 模型加载失败

**症状**:
```
Failed to load RVC model
```

**解决**:

1. 检查模型文件:
```bash
# 确保文件存在
ls stream2face/models/rvc/voice.pth
ls stream2face/models/rvc/voice.index
```

2. 验证 rvc-python 安装:
```python
import rvc_python
print(rvc_python.__version__)
```

3. 使用兼容的模型:
   - RVC v2 模型
   - 采样率 40k 或 48k

### 变声效果差

**解决**:

1. 调整音高:
```yaml
voice:
  f0_up_key: 2  # 尝试 -12 到 12 之间的值
```

2. 调整 index_rate:
```yaml
voice:
  index_rate: 0.9  # 增大以更接近目标声音
```

3. 使用更好的 f0 方法:
```yaml
voice:
  f0_method: crepe  # 最准确但最慢
```

---

## Web UI 问题

### Gradio 无法访问

**症状**:
无法打开 http://localhost:7860

**解决**:

1. 检查端口是否被占用:
```bash
netstat -ano | findstr :7860
```

2. 更改端口:
```python
# 在 app.py 中
demo.launch(server_port=7861)
```

3. 检查防火墙:
   - 允许 Python 访问网络

### 预览画面不更新

**解决**:

1. 检查浏览器控制台错误
2. 刷新页面 (Ctrl+F5)
3. 清除浏览器缓存
4. 尝试不同浏览器

### 上传文件失败

**解决**:

1. 检查文件大小限制
2. 确认文件格式支持
3. 查看服务器日志

---

## 日志分析

### 启用详细日志

```python
# 在 app.py 或 run.py 开头
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(name)s:%(lineno)d] %(levelname)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("stream2face.log")
    ]
)
```

### 常见日志信息

**正常启动**:
```
INFO: GPU: RTX 4070 | VRAM: 12288 MB | CUDA: 12.1
INFO: FaceDetector loaded (det_size=640, gpu=0)
INFO: FaceSwapper loaded: inswapper_128.onnx
INFO: Pipeline started with 3 threads
```

**警告 (可忽略)**:
```
WARNING: GFPGAN model not found. Face enhancement disabled.
```

**错误**:
```
ERROR: Failed to open input: [详细错误]
ERROR: Face processing error: [详细错误]
```

---

## 获取帮助

### 提供信息

报告问题时请包含:

1. **系统信息**:
```bash
python --version
nvidia-smi
```

2. **依赖版本**:
```bash
pip list | grep -E "torch|insightface|gradio|opencv"
```

3. **配置文件**: `config.yaml`

4. **完整错误日志**

5. **复现步骤**

### 社区支持

- GitHub Issues: https://github.com/yourusername/stream2face/issues
- Discord: [链接]
- QQ 群: [群号]

### 已知限制

1. **单虚拟摄像头**: OBS backend 只支持一个虚拟摄像头实例
2. **RVC 延迟**: 文件 I/O 开销约 150-250ms
3. **Python 3.12**: 部分依赖不兼容，必须使用 3.11
4. **多人脸**: 当前只处理最大的人脸 (可扩展)
