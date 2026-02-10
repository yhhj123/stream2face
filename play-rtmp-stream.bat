@echo off
echo ========================================
echo RTMP 流播放器
echo ========================================
echo.
echo 当前活跃的流:
echo.

REM 获取流列表
curl -s http://localhost:8080/stat | findstr /C:"<name>" | findstr /V "application"

echo.
echo ========================================
set /p stream_key="请输入要播放的流密钥 (例如: test): "
if "%stream_key%"=="" set stream_key=test

echo.
echo 正在启动播放器...
echo 流地址: rtmp://localhost:1935/live/%stream_key%
echo.

REM 使用 VLC 播放，强制视频解码
vlc --rtsp-tcp --network-caching=300 --clock-jitter=0 --video-on-top rtmp://localhost:1935/live/%stream_key%

pause
