# RVC 变声模型获取指南

## 什么是 RVC 模型？

RVC (Retrieval-based Voice Conversion) 是一个基于检索的语音转换技术。它可以将你的声音转换成其他人的声音。

## 模型文件要求

每个 RVC 模型需要两个文件：

1. **`.pth` 文件** - 模型权重文件（必需）
2. **`.index` 文件** - 索引文件（可选，提升质量）

## 获取 RVC 模型的方法

### 方法 1: 使用预训练模型（推荐新手）

从以下来源下载现成的模型：

#### 官方和推荐来源（按可访问性排序）

1. **HuggingFace** ⭐⭐⭐⭐⭐ (最推荐)
   - 主页: https://huggingface.co/models?search=rvc
   - RVC 官方模型: https://huggingface.co/lj1995/VoiceConversionWebUI
   - 预训练模型: https://huggingface.co/Kit-Lemonfoot/RVC_HuBert
   - 优点: 稳定、可靠、下载速度快

2. **GitHub Releases** ⭐⭐⭐⭐
   - RVC 项目: https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI
   - 查看 Releases 和 Issues 获取模型链接
   - 搜索关键词: "RVC pretrained models"

3. **Weights.gg** ⭐⭐⭐⭐
   - https://weights.gg/
   - 搜索 "RVC" 或 "voice conversion"
   - 易于下载和分享

4. **百度网盘/阿里云盘** ⭐⭐⭐
   - 搜索关键词: "RVC 模型下载"、"语音转换模型"
   - B站、知乎等平台有分享链接
   - 适合国内用户

5. **社区论坛**
   - Reddit: r/VoiceConversion
   - Discord: RVC Project 社区
   - 各类 AI 技术交流群

#### 推荐的测试模型
以下是一些质量较好的公开模型：

1. **通用女声**: 搜索 "RVC female voice"
2. **通用男声**: 搜索 "RVC male voice"
3. **角色声音**: 搜索具体角色名称 + "RVC"

### 方法 2: 训练自己的模型

如果你想转换成特定人的声音，需要自己训练：

#### 准备数据
1. 收集目标声音的音频文件
   - 时长: 至少 10 分钟，推荐 30+ 分钟
   - 格式: WAV, MP3, FLAC 等
   - 质量: 清晰、无背景噪音、单人说话

2. 音频预处理
   - 去除背景音乐和噪音
   - 切分成 10-30 秒的片段
   - 确保音量一致

#### 训练步骤

1. **安装 RVC WebUI**:
```bash
git clone https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI.git
cd Retrieval-based-Voice-Conversion-WebUI
# 按照官方文档安装依赖
```

2. **训练模型**:
   - 启动 WebUI: `python infer-web.py`
   - 在 "训练" 标签页上传音频
   - 配置训练参数（默认即可）
   - 开始训练（需要 GPU，约 1-2 小时）

3. **导出模型**:
   - 训练完成后，在 `logs/` 目录找到 `.pth` 文件
   - 在 `logs/` 目录找到 `.index` 文件

### 方法 3: 使用在线服务（快速测试）

一些在线平台提供预训练模型：
- **Weights.gg**: 在线试用和下载
- **Hugging Face Spaces**: 搜索 "RVC"

## 安装模型到 stream2face

### 步骤 1: 下载模型文件

下载获得的 `.pth` 和 `.index` 文件（例如 `model_name.pth` 和 `model_name.index`）

### 步骤 2: 放置文件

将文件复制到项目的 `stream2face/models/rvc/` 目录：

```
stream2face/
└── models/
    └── rvc/
        ├── voice_model_1.pth
        ├── voice_model_1.index
        ├── voice_model_2.pth
        └── voice_model_2.index
```

**重要**: `.pth` 和 `.index` 文件名必须相同（除了扩展名）。

### 步骤 3: 验证安装

运行以下命令检查模型是否被识别：

```bash
cd C:/Users/admin/dev/stream2face
.venv/Scripts/python.exe -c "from stream2face.utils.model_manager import list_rvc_models; print(list_rvc_models())"
```

应该输出你放置的模型名称列表。

### 步骤 4: 在 Web UI 中使用

1. 启动 stream2face: `python run.py`
2. 打开 Web UI (http://localhost:7861)
3. 在 "Voice Conversion" 部分:
   - 勾选 "Enable Voice Change"
   - 从下拉菜单选择你的模型
   - 调整 "Pitch Shift" (音高偏移)
4. 点击 "Start" 开始处理

## 模型参数说明

### Pitch Shift (音高偏移)
- **范围**: -12 到 +12 (半音)
- **作用**: 调整输出声音的音高
- **建议**:
  - 男声 → 女声: +12
  - 女声 → 男声: -12
  - 微调: ±1 到 ±3

### f0_method (音高提取方法)
在 `config.yaml` 中设置：

- **rmvpe** (推荐): 平衡质量和速度
- **harvest**: 速度快，质量中等
- **crepe**: 质量最高，速度慢

### index_rate (索引特征比率)
在 `config.yaml` 中设置：

- **范围**: 0.0 到 1.0
- **默认**: 0.75
- **说明**:
  - 接近 1.0: 更像目标声音
  - 接近 0.0: 保留更多原声特征

## 推荐的模型下载链接

### 测试用模型

以下是一些适合测试的公开模型（截至 2026 年）：

1. **AI Hub 推荐模型**:
   - 访问 https://www.aihub.wtf/
   - 搜索 "RVC" 或浏览 "Voice Models"
   - 选择评分高的模型下载

2. **HuggingFace 精选**:
```bash
# 示例：搜索 "RVC" 标签的模型
# https://huggingface.co/models?search=rvc&sort=trending
```

3. **社区分享**:
   - Reddit r/VoiceConversion
   - Discord RVC 社区

### 自定义模型资源

- **RVC 训练教程**: https://docs.google.com/document/d/13ebnzb_555yNL2jt9JVj8w1_MNRrjq5b
- **音频数据集**: LibriSpeech, VCTK, CommonVoice
- **预处理工具**: Audacity, Adobe Audition

## 故障排查

### 模型加载失败

**问题**: "Failed to load RVC model"

**解决**:
1. 检查文件名是否正确（`.pth` 和 `.index` 同名）
2. 确认模型文件完整（未损坏）
3. 检查模型版本（RVC v1 vs v2）
4. 查看终端日志获取详细错误

### 变声效果差

**解决**:
1. 调整 Pitch Shift (音高偏移)
2. 增大 index_rate 到 0.9
3. 更换 f0_method 到 "crepe"
4. 尝试不同的模型

### 音频延迟高

**解决**:
1. 减小 `audio_chunk_ms` (config.yaml)
2. 使用 "harvest" f0_method (更快)
3. 禁用 index (设置 index_rate=0)

## 合法性和道德使用

⚠️ **重要提醒**:

1. **版权**: 确保你有权使用音频数据
2. **隐私**: 不要未经许可模仿他人声音
3. **用途**: 仅用于合法和道德的目的
4. **声明**: 使用变声时应明确告知听众

## 更多资源

- **RVC 官方文档**: https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI/wiki
- **训练教程视频**: 搜索 "RVC training tutorial"
- **Discord 社区**: RVC Project Discord
- **技术讨论**: GitHub Issues

## 快速开始检查清单

- [ ] 下载或训练 RVC 模型 (`.pth` + `.index`)
- [ ] 将模型文件复制到 `stream2face/models/rvc/`
- [ ] 验证文件名匹配
- [ ] 运行 `list_rvc_models()` 检查
- [ ] 启动 stream2face
- [ ] 在 Web UI 中启用变声
- [ ] 选择模型并调整参数
- [ ] 测试效果并微调

如有问题，请查看 [TROUBLESHOOTING.md](TROUBLESHOOTING.md) 的"变声问题"部分。
