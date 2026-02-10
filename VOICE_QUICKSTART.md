# 🎤 变声功能快速入门

## ✅ 安装状态

- ✅ **rvc-python 0.1.5** - 已安装
- ✅ **音频设备** - 17 个输入设备, 30 个输出设备
- ✅ **所有变声模块** - 正常工作
- ⏳ **RVC 模型** - 需要下载

## 📦 获取 RVC 模型

### 快速方法（5 分钟）

#### 方法 1: HuggingFace（推荐，最稳定）

**示例：下载一个测试模型**

1. **访问 HuggingFace RVC 模型搜索页**:
   ```
   https://huggingface.co/models?search=rvc
   ```

2. **选择一个模型** (示例):
   - 搜索 "rvc model" 或 "voice conversion"
   - 选择一个有 `.pth` 文件的模型
   - 例如搜索: "rvc female", "rvc male", "rvc anime" 等

3. **下载模型文件**:
   - 进入模型页面
   - 点击 "Files and versions" 标签
   - 找到 `.pth` 文件并点击下载 (通常 50-200 MB)
   - 如果有 `.index` 文件也一并下载 (可选，提升质量)

4. **重命名文件** (重要):
   - 将下载的文件重命名为简单的名称
   - 例如: `my_voice.pth` 和 `my_voice.index`
   - 确保 `.pth` 和 `.index` 文件名相同（除扩展名）

**其他 HuggingFace 资源**:
- RVC 官方: https://huggingface.co/lj1995/VoiceConversionWebUI
- 预训练模型: https://huggingface.co/Kit-Lemonfoot/RVC_HuBert
- 直接搜索: https://huggingface.co/models?search=rvc+pretrained

#### 方法 2: 百度网盘/Google Drive

许多 RVC 模型通过网盘分享，搜索关键词：
- "RVC 模型下载"
- "RVC voice model"
- "语音转换模型"

#### 方法 3: GitHub Releases

一些项目在 GitHub 上提供预训练模型：
- https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI
- 查看 Releases 或 Issues 中的模型分享

#### 方法 4: Weights.gg

- https://weights.gg/
- 搜索 "RVC" 或 "voice conversion"

3. **放置文件**:
   ```
   stream2face/models/rvc/
   ├── voice_model.pth      # 模型权重
   └── voice_model.index    # 索引文件（可选）
   ```

4. **验证安装**:
   ```bash
   python scripts/download_rvc_model.py
   ```

### 推荐的测试模型

| 平台 | 链接 | 可访问性 | 说明 |
|------|------|----------|------|
| **HuggingFace** | https://huggingface.co/models?search=rvc | ⭐⭐⭐⭐⭐ | 最稳定，官方和社区模型 |
| **Weights.gg** | https://weights.gg/ | ⭐⭐⭐⭐ | 易于下载 |
| GitHub | 各项目 Releases | ⭐⭐⭐⭐ | 开源项目分享 |
| 百度网盘 | 搜索获取 | ⭐⭐⭐ | 中文社区分享 |
| AI Hub | https://www.aihub.wtf/ | ⭐⭐ | 可能无法访问 |

## 🎮 使用变声功能

### 步骤 1: 启动应用

```bash
# Windows
start.bat

# 或手动
.venv\Scripts\activate
python run.py
```

### 步骤 2: 配置 Web UI

1. 打开浏览器访问 http://localhost:7861
2. 在 **Voice Conversion** 部分:
   - ✅ 勾选 "Enable Voice Change"
   - 🎯 从下拉菜单选择你的模型
   - 🎚️ 调整 "Pitch Shift" (-12 到 +12)
     - 男声 → 女声: +12
     - 女声 → 男声: -12
     - 微调: ±2 到 ±5

### 步骤 3: 开始处理

1. 选择输入源（推荐先用摄像头测试）
2. 上传目标人脸照片
3. 点击 **"Start"**
4. 对着麦克风说话，听到转换后的声音

## ⚙️ 高级配置

编辑 `config.yaml` 进行更精细的调整：

```yaml
voice:
  enabled: true
  rvc_model_path: "stream2face/models/rvc/your_model.pth"
  rvc_index_path: "stream2face/models/rvc/your_model.index"

  # 音高提取方法
  f0_method: rmvpe  # rmvpe (推荐) | harvest (快) | crepe (质量高)

  # 音高偏移 (半音)
  f0_up_key: 0      # -12 到 +12

  # 索引特征比率
  index_rate: 0.75  # 0.0 到 1.0, 越高越像目标声音

performance:
  # 音频块大小 (毫秒)
  audio_chunk_ms: 100  # 减小以降低延迟，增大以提高质量
```

## 🎯 参数调优指南

### 音高偏移 (Pitch Shift)

根据声音类型调整：

| 转换类型 | 推荐值 | 说明 |
|---------|--------|------|
| 男声 → 女声 | +10 到 +12 | 升高一个八度 |
| 女声 → 男声 | -10 到 -12 | 降低一个八度 |
| 男声 → 男声 | -2 到 +2 | 微调音色 |
| 女声 → 女声 | -2 到 +2 | 微调音色 |
| 成人 → 儿童 | +5 到 +8 | 升高音调 |

### 音高提取方法 (f0_method)

| 方法 | 速度 | 质量 | 延迟 | 推荐场景 |
|------|------|------|------|----------|
| rmvpe | ⭐⭐⭐ | ⭐⭐⭐⭐ | ~150ms | **推荐日常使用** |
| harvest | ⭐⭐⭐⭐ | ⭐⭐⭐ | ~100ms | 追求低延迟 |
| crepe | ⭐⭐ | ⭐⭐⭐⭐⭐ | ~250ms | 录制/高质量 |

### 索引特征比率 (index_rate)

- **0.5-0.7**: 保留更多原声特征，适合相似声音
- **0.75** (默认): 平衡
- **0.8-0.95**: 更接近目标声音，适合差异大的转换
- **1.0**: 完全使用索引特征

## 🔧 故障排查

### 问题 1: 找不到模型

**症状**: 下拉菜单显示 "(no models found)"

**解决**:
```bash
# 1. 检查文件位置
dir stream2face\models\rvc

# 2. 确认文件名
# ✓ correct_name.pth
# ✗ correct name.pth (有空格)
# ✗ correct_name.PTH (大写)

# 3. 重新运行验证
python scripts/download_rvc_model.py
```

### 问题 2: 模型加载失败

**症状**: "Failed to load voice model"

**解决**:
1. 检查 `.pth` 和 `.index` 文件名是否匹配
2. 确认模型文件完整（未损坏）
3. 尝试不使用 `.index` 文件（只用 `.pth`）

### 问题 3: 变声效果差

**症状**: 声音失真、机器感强

**解决**:
1. 调整 Pitch Shift（通常是主要问题）
2. 增大 `index_rate` 到 0.9
3. 更换 `f0_method` 到 "crepe"
4. 尝试不同的模型

### 问题 4: 音频延迟高

**症状**: 声音滞后 >300ms

**解决**:
```yaml
# config.yaml
performance:
  audio_chunk_ms: 50  # 从 100 减小到 50

voice:
  f0_method: harvest  # 使用更快的方法
```

### 问题 5: 没有声音输出

**检查**:
```python
# 测试音频设备
python -c "import sounddevice as sd; print(sd.query_devices())"
```

确认：
- 麦克风已连接并允许访问
- 扬声器/耳机已连接
- Windows 音频设置正确

## 📊 性能指标

### 正常延迟范围

| 配置 | 延迟 | FPS | 说明 |
|------|------|-----|------|
| 最低延迟 | 150-200ms | 25-30 | harvest + 50ms chunk |
| 平衡配置 | 200-300ms | 25-30 | rmvpe + 100ms chunk |
| 高质量 | 300-400ms | 20-25 | crepe + 100ms chunk |

### 系统资源占用

- **GPU 显存**: +2-3 GB (RVC 模型)
- **CPU**: 10-20% (音频处理)
- **总延迟**: 换脸延迟 (~130ms) + 变声延迟 (~200ms) = ~330ms

## 🎓 进阶使用

### 训练自己的声音模型

1. 收集 30+ 分钟的清晰录音
2. 使用 RVC WebUI 训练模型
3. 导出 `.pth` 和 `.index` 文件
4. 放入 `stream2face/models/rvc/`

详见: [docs/RVC_MODELS.md](docs/RVC_MODELS.md)

### 批量处理视频

```bash
# 1. 在 config.yaml 中设置
input:
  type: file
  file_path: "input_video.mp4"

voice:
  enabled: true
  rvc_model_path: "..."

# 2. 启动并让其处理完整个视频
python run.py
```

### OBS 集成

1. stream2face 输出到虚拟摄像头
2. OBS 捕获虚拟摄像头视频
3. OBS 捕获虚拟音频设备（需要 VB-Cable 等工具）
4. 组合后推流/录制

## 📚 更多资源

- **详细模型指南**: [docs/RVC_MODELS.md](docs/RVC_MODELS.md)
- **配置说明**: [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- **故障排查**: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
- **API 文档**: [docs/API.md](docs/API.md)

## ⚖️ 使用提醒

变声技术应合法、道德地使用：
- ✅ 个人娱乐和创作
- ✅ 内容创作（需声明）
- ✅ 游戏和直播（需告知观众）
- ❌ 冒充他人
- ❌ 欺诈和诈骗
- ❌ 侵犯隐私

## 🆘 需要帮助？

1. 查看 [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)
2. 运行诊断脚本: `python scripts/download_rvc_model.py`
3. 检查日志: 启动时设置 `logging.DEBUG`
4. 提交 Issue: https://github.com/yourusername/stream2face/issues

---

**准备好了吗？** 下载一个模型，启动应用，开始体验变声功能吧！🎉
