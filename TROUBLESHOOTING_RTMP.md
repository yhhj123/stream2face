# RTMP 流播放问题故障排查

## 问题：只有声音没有画面

### 🔍 诊断步骤

#### 1. 确认流是否包含视频数据

**查看 RTMP 服务器状态**:
```bash
curl http://localhost:8080/stat
```

查找关键信息：
```xml
<bw_video>6381808</bw_video>  <!-- 视频带宽 >0 表示有视频 -->
<bw_audio>180016</bw_audio>   <!-- 音频带宽 >0 表示有音频 -->

<video>
  <width>720</width>            <!-- 视频分辨率 -->
  <height>1280</height>
  <frame_rate>30</frame_rate>   <!-- 帧率 -->
  <codec>H264</codec>           <!-- 视频编码 -->
</video>
```

✅ **如果 `bw_video > 0`**: 说明视频流正常，问题在播放器
❌ **如果 `bw_video = 0`**: 说明 OBS 没有推送视频，需要检查 OBS 配置

#### 2. 检查 OBS 配置

##### 2.1 确认添加了视频源

在 OBS 主界面：
1. 查看 **"来源"** 面板
2. 确保至少有一个视频源：
   - ✅ 显示器捕获
   - ✅ 窗口捕获
   - ✅ 视频捕获设备（摄像头）
   - ✅ 游戏捕获
   - ✅ 图像/幻灯片

3. 确认预览窗口有画面

##### 2.2 检查输出设置

**OBS → 设置 → 输出**:

```
输出模式:      简单
视频比特率:    2500 Kbps
编码器:        软件 (x264) 或 硬件 (NVENC/QuickSync)
```

**如果使用高级模式**:
```
编码器:        x264 或 NVENC H.264
比特率控制:    CBR
比特率:        2500 Kbps
关键帧间隔:    2 秒
CPU 使用预设:  veryfast
配置:          baseline 或 main
```

##### 2.3 检查视频设置

**OBS → 设置 → 视频**:

```
基础分辨率:    1920x1080 (或你的屏幕分辨率)
输出分辨率:    1280x720 或 1920x1080
缩小过滤器:    双线性
帧率:          30 FPS
```

#### 3. 修复播放器问题

### ✅ 解决方案 1: 使用优化的 VLC 参数

```bash
# 标准播放
vlc --rtsp-tcp --network-caching=300 rtmp://localhost:1935/live/test

# 强制视频渲染
vlc --vout directx --avcodec-hw any rtmp://localhost:1935/live/test

# 禁用硬件加速（如果硬件解码有问题）
vlc --avcodec-hw none rtmp://localhost:1935/live/test
```

### ✅ 解决方案 2: 使用 ffplay

ffplay 通常更稳定：

```bash
# 基础播放
ffplay rtmp://localhost:1935/live/test

# 低延迟播放
ffplay -fflags nobuffer -flags low_delay -framedrop rtmp://localhost:1935/live/test

# 强制视频解码
ffplay -vcodec h264 rtmp://localhost:1935/live/test
```

### ✅ 解决方案 3: 使用 mpv 播放器

```bash
# 安装 mpv (如果没有)
# Windows: choco install mpv
# 或从 https://mpv.io/installation/ 下载

# 播放
mpv rtmp://localhost:1935/live/test

# 低延迟模式
mpv --profile=low-latency rtmp://localhost:1935/live/test
```

### ✅ 解决方案 4: 转码后播放

如果播放器解码有问题，可以先转码：

```bash
# 转码为 RTSP (更兼容)
ffmpeg -i rtmp://localhost:1935/live/test -c copy -f rtsp rtsp://localhost:8554/test

# 转码为 HLS (浏览器播放)
ffmpeg -i rtmp://localhost:1935/live/test -c copy -f hls -hls_time 2 output.m3u8
```

### ✅ 解决方案 5: 检查视频编解码器

```bash
# 分析流信息
ffprobe rtmp://localhost:1935/live/test

# 查看输出中的视频流信息:
# Stream #0:0: Video: h264, yuv420p, 1280x720, 30 fps
```

如果没有视频流信息，说明 OBS 没有正确编码视频。

## 🔧 OBS 常见问题修复

### 问题 1: OBS 预览有画面，推流无画面

**原因**: 编码器设置错误

**解决**:
1. OBS → 设置 → 输出
2. 输出模式改为 **"简单"**
3. 视频编码器选择 **"软件 (x264)"**
4. 点击应用并重新开始推流

### 问题 2: 画面是黑屏

**原因**: 捕获源没有权限或被阻止

**解决**:
1. 以管理员身份运行 OBS
2. 检查 Windows 隐私设置（相机/屏幕录制权限）
3. 如果捕获游戏，确保游戏以窗口模式运行

### 问题 3: 画面卡住不动

**原因**: 关键帧间隔设置错误

**解决**:
1. OBS → 设置 → 输出 → 高级
2. 关键帧间隔设置为 **"2"** 秒
3. 重启推流

### 问题 4: 编码器启动失败

**原因**: GPU 不支持或驱动问题

**解决**:
1. 改用软件编码器 (x264)
2. 更新显卡驱动
3. 降低分辨率和帧率

## 📱 特殊情况：竖屏视频

你的当前流是 **720x1280 (竖屏)**，这可能导致某些播放器显示异常。

### 解决方法 1: OBS 中调整分辨率

**OBS → 设置 → 视频**:
```
基础分辨率:    1920x1080 (横屏)
输出分辨率:    1280x720 (横屏)
```

### 解决方法 2: 播放时旋转

```bash
# VLC 播放时旋转
vlc --video-filter=rotate{angle=90} rtmp://localhost:1935/live/test

# ffplay 播放时旋转
ffplay -vf "transpose=1" rtmp://localhost:1935/live/test
```

## 🎯 推荐的完整配置

### OBS 设置

**推流**:
```
服务:       自定义...
服务器:     rtmp://localhost:1935/live
串流密钥:   test
```

**输出 (简单模式)**:
```
视频比特率:    2500 Kbps
编码器:        软件 (x264)
音频比特率:    160
```

**视频**:
```
基础分辨率:    1920x1080
输出分辨率:    1280x720
帧率:          30 FPS
```

### 播放命令

```bash
# 推荐: ffplay 低延迟播放
ffplay -fflags nobuffer -flags low_delay rtmp://localhost:1935/live/test

# 备选: VLC 优化播放
vlc --rtsp-tcp --network-caching=300 rtmp://localhost:1935/live/test
```

## 🧪 测试脚本

### 测试 1: 验证流完整性

```bash
# 分析流
ffprobe rtmp://localhost:1935/live/test 2>&1 | grep Stream

# 应该看到:
# Stream #0:0: Video: h264 ...
# Stream #0:1: Audio: aac ...
```

### 测试 2: 录制测试

```bash
# 录制 10 秒进行测试
ffmpeg -i rtmp://localhost:1935/live/test -t 10 -c copy test_output.mp4

# 播放录制的文件
vlc test_output.mp4
```

如果录制的文件有画面，说明流本身正常，是播放器实时解码的问题。

### 测试 3: 使用简单播放器

创建 HTML 播放器（需要 flv.js）:

```html
<!DOCTYPE html>
<html>
<head>
    <script src="https://cdn.jsdelivr.net/npm/flv.js/dist/flv.min.js"></script>
</head>
<body>
    <video id="videoElement" controls width="640" height="480"></video>
    <script>
        if (flvjs.isSupported()) {
            var videoElement = document.getElementById('videoElement');
            var flvPlayer = flvjs.createPlayer({
                type: 'flv',
                url: 'http://localhost:8080/live?app=live&stream=test'
            });
            flvPlayer.attachMediaElement(videoElement);
            flvPlayer.load();
            flvPlayer.play();
        }
    </script>
</body>
</html>
```

## 📞 快速诊断清单

运行这个检查：

```bash
# 1. 检查 RTMP 服务器
docker ps --filter "name=stream2face-rtmp"

# 2. 检查流状态
curl http://localhost:8080/stat | grep bw_video

# 3. 分析流
ffprobe rtmp://localhost:1935/live/test 2>&1 | grep Video

# 4. 测试播放
ffplay rtmp://localhost:1935/live/test
```

## 🆘 仍然无法解决？

1. **截图发送**:
   - OBS 输出设置截图
   - OBS 视频设置截图
   - 播放器错误信息

2. **提供日志**:
   ```bash
   # RTMP 服务器日志
   docker logs stream2face-rtmp

   # 流分析结果
   ffprobe rtmp://localhost:1935/live/test
   ```

3. **尝试其他测试**:
   - 推流测试视频文件看是否正常
   - 在其他电脑上播放看是否正常

---

**大多数情况下，使用 ffplay 可以解决播放问题！** 🎉
