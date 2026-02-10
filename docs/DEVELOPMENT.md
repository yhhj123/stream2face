# stream2face 开发指南

## 开发环境设置

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/stream2face.git
cd stream2face
```

### 2. 创建虚拟环境

```bash
# 使用 uv (推荐)
uv venv .venv --python 3.11

# 或使用 venv
py -3.11 -m venv .venv
```

### 3. 激活虚拟环境

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows CMD
.venv\Scripts\activate.bat

# Linux/Mac
source .venv/bin/activate
```

### 4. 安装依赖

```bash
# 使用 uv (更快)
uv pip install -r requirements.txt

# 或使用 pip
pip install -r requirements.txt
```

### 5. 下载模型

```bash
# 下载 InsightFace 模型
python scripts/download_models.py

# 手动下载 inswapper_128.onnx
# 访问: https://github.com/deepinsight/insightface/issues/2278
# 下载后放到: stream2face/models/inswapper_128.onnx
```

### 6. 验证安装

```bash
python -c "import torch; print(torch.cuda.is_available())"
# 应输出: True
```

## 项目结构

```
stream2face/
├── run.py                    # 入口点
├── config.yaml               # 配置文件
├── requirements.txt          # 依赖
├── pyproject.toml            # 项目元数据
├── docs/                     # 文档
│   ├── ARCHITECTURE.md       # 架构设计
│   ├── API.md                # API 文档
│   ├── DEVELOPMENT.md        # 本文档
│   └── TROUBLESHOOTING.md    # 故障排查
├── scripts/
│   └── download_models.py    # 模型下载脚本
├── tests/
│   ├── test_face_pipeline.py
│   └── test_voice_pipeline.py
└── stream2face/
    ├── __init__.py
    ├── app.py                # Gradio Web UI
    ├── config.py             # 配置加载
    ├── orchestrator.py       # 管道编排器
    ├── input/                # 输入模块
    │   ├── base.py
    │   ├── webcam.py
    │   ├── file.py
    │   └── rtmp.py
    ├── face/                 # 换脸模块
    │   ├── detector.py
    │   ├── swapper.py
    │   ├── enhancer.py
    │   └── pipeline.py
    ├── voice/                # 变声模块
    │   ├── audio_io.py
    │   ├── rvc_engine.py
    │   └── pipeline.py
    ├── output/               # 输出模块
    │   ├── base.py
    │   ├── virtual_camera.py
    │   ├── rtmp_output.py
    │   └── preview.py
    ├── utils/                # 工具
    │   ├── frame_buffer.py
    │   ├── gpu.py
    │   ├── timer.py
    │   └── model_manager.py
    └── models/               # 模型文件 (.gitignore)
        ├── buffalo_l/
        ├── inswapper_128.onnx
        └── rvc/
```

## 代码规范

### Python 版本

- **必须**: Python 3.10 或 3.11
- **不支持**: Python 3.12+ (部分 ML 库不兼容)

### 代码风格

使用 Black + isort:

```bash
# 安装工具
pip install black isort

# 格式化代码
black stream2face/
isort stream2face/

# 检查
black --check stream2face/
```

### 类型注解

使用 Python 类型提示:

```python
from __future__ import annotations  # 允许前向引用

def process_frame(frame: np.ndarray) -> np.ndarray:
    """处理视频帧。

    Args:
        frame: BGR numpy 数组 (H, W, 3)

    Returns:
        处理后的帧
    """
    return frame
```

### 文档字符串

使用 Google 风格:

```python
def function(param1: int, param2: str) -> bool:
    """简短描述。

    详细描述 (可选)。

    Args:
        param1: 参数1说明
        param2: 参数2说明

    Returns:
        返回值说明

    Raises:
        ValueError: 何时抛出

    Example:
        >>> function(1, "test")
        True
    """
    pass
```

### 日志

使用 logging 模块:

```python
import logging

logger = logging.getLogger(__name__)

logger.debug("调试信息")
logger.info("正常信息")
logger.warning("警告")
logger.error("错误")
```

## 开发工作流

### 1. 功能开发

```bash
# 创建功能分支
git checkout -b feature/new-feature

# 编写代码
# ...

# 测试
python -m pytest tests/

# 提交
git add .
git commit -m "feat: add new feature"
git push origin feature/new-feature
```

### 2. Bug 修复

```bash
git checkout -b fix/bug-description

# 修复 bug
# ...

# 添加测试
# tests/test_fix.py

# 提交
git commit -m "fix: resolve issue with ..."
```

### 3. 代码审查

- 所有更改通过 Pull Request
- 至少一人审查
- 所有测试通过
- 代码风格检查通过

## 测试

### 运行测试

```bash
# 全部测试
pytest

# 单个文件
pytest tests/test_face_pipeline.py

# 带覆盖率
pytest --cov=stream2face

# 详细输出
pytest -v
```

### 编写测试

```python
# tests/test_face_pipeline.py
import pytest
import numpy as np
from stream2face.face.detector import FaceDetector

def test_face_detector():
    detector = FaceDetector(det_size=640, gpu_id=0)
    detector.load()

    # 测试图像 (白色 640x640)
    frame = np.ones((640, 640, 3), dtype=np.uint8) * 255

    faces = detector.detect(frame)
    assert isinstance(faces, list)

@pytest.fixture
def sample_config():
    from stream2face.config import AppConfig
    return AppConfig()
```

## 调试

### 启用调试日志

```python
# 在 app.py 或 run.py 中
logging.basicConfig(
    level=logging.DEBUG,  # 改为 DEBUG
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
```

### 使用 VSCode 调试器

`.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: stream2face",
            "type": "debugpy",
            "request": "launch",
            "program": "${workspaceFolder}/run.py",
            "console": "integratedTerminal",
            "justMyCode": false
        }
    ]
}
```

### 性能分析

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# 运行代码
pipeline.process_frame(frame)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(20)
```

## 常见开发任务

### 添加新的输入源

1. 创建新类继承 `InputSource`
2. 实现所有抽象方法
3. 在 `orchestrator._create_input_source()` 注册
4. 添加配置选项到 `InputConfig`
5. 编写测试

示例:

```python
# stream2face/input/srt.py
from stream2face.input.base import InputSource

class SRTSource(InputSource):
    def __init__(self, url: str, width: int, height: int):
        self._url = url
        # ...

    def open(self) -> None:
        # 使用 FFmpeg 打开 SRT 流
        pass

    # 实现其他方法...
```

### 添加新的处理模块

1. 创建模块目录 (如 `stream2face/style/`)
2. 创建 pipeline 类
3. 在 `orchestrator.initialize()` 中初始化
4. 添加处理线程或集成到现有线程
5. 更新配置类

### 优化性能

**跳帧处理**:

```python
self._frame_count = 0
self._process_interval = 2  # 每2帧处理一次

if self._frame_count % self._process_interval == 0:
    result = expensive_operation(frame)
else:
    result = frame

self._frame_count += 1
```

**批处理**:

```python
batch_frames = []
while len(batch_frames) < batch_size:
    frame = buffer.get()
    if frame is not None:
        batch_frames.append(frame)

# 批量处理
results = model.process_batch(batch_frames)
```

**GPU 显存优化**:

```python
import torch

# 使用 FP16
model.half()

# 禁用梯度
with torch.no_grad():
    output = model(input)

# 清理缓存
torch.cuda.empty_cache()
```

## 发布流程

### 版本号

遵循语义化版本 (SemVer):
- `0.1.0` - 初始版本
- `0.1.1` - Bug 修复
- `0.2.0` - 新功能
- `1.0.0` - 正式版本

### 构建发布

```bash
# 更新版本号
# 编辑 stream2face/__init__.py 和 pyproject.toml

# 打标签
git tag v0.1.0
git push origin v0.1.0

# 构建 wheel
pip install build
python -m build

# 上传到 PyPI (可选)
pip install twine
twine upload dist/*
```

## Git 提交规范

使用约定式提交:

- `feat:` - 新功能
- `fix:` - Bug 修复
- `docs:` - 文档更新
- `style:` - 代码格式 (不影响功能)
- `refactor:` - 重构
- `perf:` - 性能优化
- `test:` - 添加测试
- `chore:` - 构建/工具更改

示例:

```bash
git commit -m "feat: add SRT stream input support"
git commit -m "fix: resolve memory leak in frame buffer"
git commit -m "docs: update API documentation"
```

## 依赖管理

### 添加新依赖

```bash
# 安装
pip install new-package

# 更新 requirements.txt
pip freeze | grep new-package >> requirements.txt

# 或手动添加版本约束
echo "new-package>=1.0,<2.0" >> requirements.txt
```

### 升级依赖

```bash
# 升级所有包
pip install -U -r requirements.txt

# 升级单个包
pip install -U torch

# 更新 requirements.txt
pip freeze > requirements.txt
```

## CI/CD (可选)

### GitHub Actions

`.github/workflows/ci.yml`:

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov
      - name: Run tests
        run: pytest --cov=stream2face
      - name: Check code style
        run: |
          pip install black isort
          black --check stream2face/
          isort --check stream2face/
```

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

**Pull Request 检查清单**:

- [ ] 代码通过所有测试
- [ ] 添加了必要的测试
- [ ] 更新了文档
- [ ] 遵循代码规范
- [ ] 提交信息清晰

## 资源链接

- **InsightFace**: https://github.com/deepinsight/insightface
- **RVC**: https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI
- **Gradio**: https://www.gradio.app/docs
- **pyvirtualcam**: https://github.com/letmaik/pyvirtualcam
- **FFmpeg**: https://ffmpeg.org/documentation.html
