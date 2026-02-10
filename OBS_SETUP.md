# OBS 推流到 RTMP 服务器配置指南

## 问题：提示"没有推流码"

**原因**: OBS 要求必须填写"串流密钥"字段，即使是自定义 RTMP 服务器。

**解决**: 推流码（串流密钥）可以是任意字符串，例如 `test`、`mystream`、`obs123` 等。

## 📝 详细配置步骤

### 步骤 1: 打开 OBS 设置

1. 打开 OBS Studio
2. 点击菜单 **文件** → **设置**
3. 或直接点击右下角的 **设置** 按钮

### 步骤 2: 配置推流设置

1. 在设置窗口左侧，选择 **"推流"** (Stream)

2. **服务 (Service)** 设置:
   ```
   选择: 自定义... (Custom...)
   ```

3. **服务器 (Server)** 设置:
   ```
   填写: rtmp://localhost:1935/live
   ```

   ⚠️ **注意**:
   - 地址是 `rtmp://localhost:1935/live`
   - 不要在后面加推流码！
   - `/live` 是应用名称，必须包含

4. **串流密钥 (Stream Key)** 设置:
   ```
   填写: test
   ```

   💡 **说明**:
   - 可以填写任意字符串
   - 建议使用简单的名称，如 `test`、`mystream`、`obs`
   - 这个密钥将成为流的标识符
   - 最终推流地址会是: `rtmp://localhost:1935/live/test`

5. 其他设置:
   - **使用身份验证**: 不勾选
   - **显示所有服务**: 不需要

### 步骤 3: 点击"应用"和"确定"

完成配置后，点击右下角的 **"应用"** 按钮，然后点击 **"确定"**。

### 步骤 4: 开始推流

1. 在 OBS 主界面右下角，点击 **"开始推流"** 按钮
2. 如果配置正确，按钮会变成 **"停止推流"**
3. 底部状态栏会显示推流时长和码率

## 🎯 配置示例

### 示例 1: 基础测试配置

```
服务:       自定义...
服务器:     rtmp://localhost:1935/live
串流密钥:   test
```

**播放地址**: `rtmp://localhost:1935/live/test`

### 示例 2: 用于 stream2face 输入

```
服务:       自定义...
服务器:     rtmp://localhost:1935/live
串流密钥:   input
```

**播放地址**: `rtmp://localhost:1935/live/input`

**stream2face 配置**:
```yaml
input:
  type: rtmp
  rtmp_url: "rtmp://localhost:1935/live/input"
```

### 示例 3: 使用带录制的应用

```
服务:       自定义...
服务器:     rtmp://localhost:1935/show
串流密钥:   myshow
```

**说明**: 推流到 `/show` 应用会自动录制到 `rtmp-recordings/` 目录

## 🔍 验证推流

### 方法 1: 查看 OBS 状态

推流成功后，OBS 底部会显示：
```
● 直播 00:01:23  |  2500 kb/s  |  30 fps
```

### 方法 2: 查看 RTMP 服务器状态

打开浏览器访问:
```
http://localhost:8080/stat
```

你应该能看到活跃的流信息。

### 方法 3: 用 VLC 播放

```bash
vlc rtmp://localhost:1935/live/test
```

将 `test` 替换成你设置的串流密钥。

### 方法 4: 用 ffplay 播放

```bash
ffplay rtmp://localhost:1935/live/test
```

## 🎬 完整测试流程

### 1. 在 OBS 中设置场景

1. 添加视频源（摄像头、窗口捕获、显示器捕获等）
2. 添加音频源
3. 调整布局

### 2. 配置推流

```
服务:       自定义...
服务器:     rtmp://localhost:1935/live
串流密钥:   obs_test
```

### 3. 开始推流

点击 **"开始推流"** 按钮

### 4. 播放验证

**新开一个终端或 VLC**:
```bash
# 方法 1: VLC 播放器
vlc rtmp://localhost:1935/live/obs_test

# 方法 2: ffplay 命令行
ffplay rtmp://localhost:1935/live/obs_test
```

### 5. 查看状态

浏览器打开:
```
http://localhost:8080/stat
```

应该能看到类似这样的信息：
```xml
<stream>
  <name>obs_test</name>
  <time>12345</time>
  <bw_video>2500000</bw_video>
  <nclients>1</nclients>
</stream>
```

## 🔧 常见问题

### 问题 1: 推流失败，显示"无法连接"

**检查**:
1. RTMP 服务器是否在运行:
   ```bash
   docker ps --filter "name=stream2face-rtmp"
   ```

2. 端口 1935 是否被占用:
   ```bash
   netstat -ano | grep 1935
   ```

3. 服务器地址是否正确:
   - ✅ `rtmp://localhost:1935/live`
   - ❌ `rtmp://localhost:1935/live/test` (不要在服务器地址中包含密钥)

### 问题 2: 推流成功但无法播放

**检查**:
1. 播放地址是否正确:
   - 服务器: `rtmp://localhost:1935/live`
   - 密钥: `test`
   - 播放地址: `rtmp://localhost:1935/live/test` (服务器+密钥)

2. 查看服务器日志:
   ```bash
   docker logs -f stream2face-rtmp
   ```

### 问题 3: 画面卡顿或延迟高

**优化设置**:

1. **降低码率** (OBS 设置 → 输出):
   ```
   视频比特率: 2500 Kbps (推荐)
   关键帧间隔: 2 秒
   ```

2. **降低分辨率** (OBS 设置 → 视频):
   ```
   输出分辨率: 1280x720 (推荐)
   帧率: 30 fps
   ```

3. **使用更快的编码预设** (OBS 设置 → 输出 → 编码器):
   ```
   编码器: x264
   预设: veryfast 或 ultrafast
   ```

### 问题 4: "没有推流码"错误

**解决方法**:
- **必须填写串流密钥**，不能留空
- 可以填写任意字符串，例如: `test`, `abc123`, `mystream`
- 这是 OBS 的强制要求，即使对于自定义服务器

## 🎯 推荐配置

### 推流配置 (OBS 设置 → 推流)

```
服务:       自定义...
服务器:     rtmp://localhost:1935/live
串流密钥:   test
```

### 输出配置 (OBS 设置 → 输出)

```
输出模式:   简单
视频比特率: 2500 Kbps
编码器:     软件 (x264)
音频比特率: 160
```

### 视频配置 (OBS 设置 → 视频)

```
基础分辨率:   1920x1080
输出分辨率:   1280x720
缩小过滤器:   双线性
帧率:         30 fps
```

### 高级配置 (OBS 设置 → 高级)

```
进程优先级:   正常
色彩格式:     NV12
色彩空间:     709
```

## 🚀 与 stream2face 集成

### 完整工作流程

```
OBS (原始画面)
    ↓ 推流
    rtmp://localhost:1935/live/source
    ↓
RTMP 服务器
    ↓ stream2face 拉流
stream2face (换脸 + 变声)
    ↓ 推流
    rtmp://localhost:1935/live/output
    ↓
RTMP 服务器
    ↓ 拉流播放
VLC / 其他播放器
```

### OBS 配置

```
服务:       自定义...
服务器:     rtmp://localhost:1935/live
串流密钥:   source
```

### stream2face 配置 (config.yaml)

```yaml
input:
  type: rtmp
  rtmp_url: "rtmp://localhost:1935/live/source"

face_swap:
  enabled: true
  target_face_image: "path/to/face.jpg"

voice:
  enabled: true
  rvc_model_path: "stream2face/models/rvc/G_RigelFT_40k_9801520.pth"
  f0_up_key: 12

output:
  rtmp_enabled: true
  rtmp_url: "rtmp://localhost:1935/live/output"
```

### 播放处理后的流

```bash
vlc rtmp://localhost:1935/live/output
```

## 📝 快速参考卡片

复制粘贴这个配置：

```
┌─────────────────────────────────┐
│     OBS 推流配置快速参考         │
├─────────────────────────────────┤
│ 服务:     自定义...              │
│ 服务器:   rtmp://localhost:1935/live │
│ 串流密钥: test                   │
│                                 │
│ 播放地址:                        │
│ rtmp://localhost:1935/live/test │
└─────────────────────────────────┘
```

## 🆘 还有问题？

1. 查看 RTMP 服务器日志:
   ```bash
   docker logs -f stream2face-rtmp
   ```

2. 查看服务器状态:
   ```
   http://localhost:8080/stat
   ```

3. 验证网络连接:
   ```bash
   telnet localhost 1935
   ```

4. 重启 RTMP 服务器:
   ```bash
   docker-compose restart
   ```

---

**现在可以开始推流了！** 🎉
