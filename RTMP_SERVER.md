# RTMP 服务器使用指南

本地 RTMP 服务器用于测试 stream2face 的 RTMP 输入/输出功能。

## 快速启动

### 启动 RTMP 服务器

```bash
# 启动容器
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止容器
docker-compose down
```

## 端口说明

| 端口 | 用途 | 访问方式 |
|------|------|----------|
| **1935** | RTMP 推流/拉流 | rtmp://localhost:1935/live/stream_key |
| **8080** | HTTP-FLV 播放 | http://localhost:8080/live?app=live&stream=stream_key |
| **8080** | RTMP 状态页 | http://localhost:8080/stat |
| **8080** | HLS 播放 | http://localhost:8080/hls/stream_key.m3u8 |

## RTMP 应用说明

### 1. `/live` 应用（默认，无录制）

**推流地址**:
```
rtmp://localhost:1935/live/test
```

**拉流地址**:
```
rtmp://localhost:1935/live/test
```

**用途**: 日常测试，不保存录制文件

### 2. `/show` 应用（带录制）

**推流地址**:
```
rtmp://localhost:1935/show/mystream
```

**录制保存位置**:
```
./rtmp-recordings/mystream_YYYYMMDD_HHMMSS.flv
```

**用途**: 需要保存录制内容时使用

## 使用场景

### 场景 1: stream2face 推流到 RTMP 服务器

**stream2face 配置** (config.yaml):
```yaml
output:
  rtmp_enabled: true
  rtmp_url: "rtmp://localhost:1935/live/output"
```

**播放推送的流**:
- VLC: 打开网络串流 → `rtmp://localhost:1935/live/output`
- ffplay: `ffplay rtmp://localhost:1935/live/output`
- 浏览器 (HTTP-FLV): `http://localhost:8080/live?app=live&stream=output`

### 场景 2: OBS 推流 → RTMP → stream2face 拉流

**步骤 1: OBS 推流到 RTMP 服务器**
- OBS → 设置 → 推流
- 服务: 自定义
- 服务器: `rtmp://localhost:1935/live`
- 串流密钥: `input`

**步骤 2: stream2face 拉流处理**
```yaml
# config.yaml
input:
  type: rtmp
  rtmp_url: "rtmp://localhost:1935/live/input"
```

**步骤 3: stream2face 处理后推流**
```yaml
output:
  rtmp_enabled: true
  rtmp_url: "rtmp://localhost:1935/live/output"
```

### 场景 3: 测试完整的直播流程

```
OBS (原始画面)
    ↓ 推流
RTMP 服务器 (rtmp://localhost:1935/live/source)
    ↓ 拉流
stream2face (换脸 + 变声处理)
    ↓ 推流
RTMP 服务器 (rtmp://localhost:1935/live/processed)
    ↓ 拉流/观看
VLC / 浏览器 / OBS
```

**配置示例**:

1. **OBS 推流配置**:
   - 服务器: `rtmp://localhost:1935/live`
   - 串流密钥: `source`

2. **stream2face 配置** (config.yaml):
   ```yaml
   input:
     type: rtmp
     rtmp_url: "rtmp://localhost:1935/live/source"

   output:
     rtmp_enabled: true
     rtmp_url: "rtmp://localhost:1935/live/processed"
   ```

3. **观看处理后的流**:
   - VLC: `rtmp://localhost:1935/live/processed`
   - 浏览器: `http://localhost:8080/live?app=live&stream=processed`

## 播放工具

### VLC 播放器
```bash
# 播放 RTMP 流
vlc rtmp://localhost:1935/live/test

# 播放 HTTP-FLV
vlc http://localhost:8080/live?app=live&stream=test
```

### ffplay (FFmpeg 自带)
```bash
# 播放 RTMP 流
ffplay rtmp://localhost:1935/live/test

# 播放 HTTP-FLV
ffplay http://localhost:8080/live?app=live&stream=test
```

### 浏览器播放器

访问 HTTP-FLV 播放器（需要支持 Flash 或使用 flv.js）:
```
http://localhost:8080/live?app=live&stream=test
```

或使用在线播放器:
- https://www.bilibili.com/blackboard/html5player.html
- 输入: `http://localhost:8080/live?app=live&stream=test`

## 测试推流

### 使用 FFmpeg 推流测试视频

```bash
# 推流测试视频文件
ffmpeg -re -i test_video.mp4 -c copy -f flv rtmp://localhost:1935/live/test

# 推流摄像头
ffmpeg -f dshow -i video="摄像头名称" -f flv rtmp://localhost:1935/live/webcam

# 推流桌面录屏
ffmpeg -f gdigrab -i desktop -f flv rtmp://localhost:1935/live/desktop
```

### 使用 OBS 推流

1. OBS → 设置 → 推流
2. 服务: 自定义
3. 服务器: `rtmp://localhost:1935/live`
4. 串流密钥: `mystream`
5. 点击"开始推流"

## 查看服务器状态

访问 RTMP 状态页:
```
http://localhost:8080/stat
```

可以看到:
- 当前活跃的流
- 客户端连接信息
- 带宽使用情况

## 常用命令

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f rtmp-server

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 查看录制文件
ls -lh rtmp-recordings/

# 清理录制文件
rm rtmp-recordings/*.flv
```

## 故障排查

### 问题 1: 端口被占用

```bash
# 检查端口占用
netstat -ano | grep 1935
netstat -ano | grep 8080

# 修改 docker-compose.yml 中的端口映射
ports:
  - "11935:1935"  # 改为其他端口
  - "18080:80"
```

### 问题 2: 无法推流

1. 检查容器是否运行: `docker ps`
2. 检查防火墙设置
3. 查看容器日志: `docker-compose logs rtmp-server`

### 问题 3: 播放卡顿

1. 检查网络带宽
2. 降低推流码率
3. 检查 CPU/GPU 使用率

## 高级配置

### 启用录制

编辑 `rtmp-config/nginx.conf`:
```nginx
application live {
    live on;
    record all;  # 启用录制
    record_path /tmp/recordings;
    record_suffix _%Y%m%d_%H%M%S.flv;
}
```

重启容器:
```bash
docker-compose restart
```

### 添加推流认证

编辑 `rtmp-config/nginx.conf`:
```nginx
application live {
    live on;

    # 简单的推流密钥验证
    on_publish http://localhost/auth;
}
```

## 集成到 stream2face

### config.yaml 示例配置

```yaml
# RTMP 输入
input:
  type: rtmp
  rtmp_url: "rtmp://localhost:1935/live/input"

# RTMP 输出
output:
  rtmp_enabled: true
  rtmp_url: "rtmp://localhost:1935/live/output"
  rtmp_fps: 30
  rtmp_bitrate: "2500k"
```

## 性能优化

1. **调整缓冲区大小**:
   ```nginx
   rtmp {
       server {
           chunk_size 4096;
       }
   }
   ```

2. **限制连接数**:
   ```nginx
   application live {
       max_connections 100;
   }
   ```

3. **启用 GOP 缓存**:
   ```nginx
   application live {
       wait_key on;
       wait_video on;
   }
   ```

## 资源

- nginx-rtmp 官方文档: https://github.com/arut/nginx-rtmp-module
- Docker 镜像: https://hub.docker.com/r/tiangolo/nginx-rtmp
- FFmpeg 文档: https://ffmpeg.org/documentation.html

---

**准备好了吗？** 启动 RTMP 服务器开始测试 stream2face 的流媒体功能吧！🎬
