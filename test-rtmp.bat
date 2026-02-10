@echo off
echo ========================================
echo RTMP 服务器测试工具
echo ========================================
echo.
echo 请选择测试场景:
echo.
echo [1] 启动 RTMP 服务器
echo [2] 停止 RTMP 服务器
echo [3] 查看服务器状态
echo [4] 推送测试视频流
echo [5] 用 VLC 播放测试流
echo [6] 查看所有活跃的流
echo [7] 退出
echo.
set /p choice="请输入选项 (1-7): "

if "%choice%"=="1" goto start_server
if "%choice%"=="2" goto stop_server
if "%choice%"=="3" goto check_status
if "%choice%"=="4" goto push_stream
if "%choice%"=="5" goto play_stream
if "%choice%"=="6" goto list_streams
if "%choice%"=="7" goto end

:start_server
echo.
echo 正在启动 RTMP 服务器...
docker-compose up -d
echo.
echo ✓ RTMP 服务器已启动
echo   - RTMP 地址: rtmp://localhost:1935/live/[stream_key]
echo   - 状态页: http://localhost:8080/stat
echo.
pause
goto end

:stop_server
echo.
echo 正在停止 RTMP 服务器...
docker-compose down
echo.
echo ✓ RTMP 服务器已停止
echo.
pause
goto end

:check_status
echo.
echo RTMP 服务器状态:
echo ========================================
docker ps --filter "name=stream2face-rtmp"
echo.
echo 访问状态页: http://localhost:8080/stat
start http://localhost:8080/stat
pause
goto end

:push_stream
echo.
echo 推送测试视频流
echo ========================================
echo.
set /p stream_key="请输入流密钥 (例如: test): "
if "%stream_key%"=="" set stream_key=test
echo.
echo 正在生成测试视频流并推送到: rtmp://localhost:1935/live/%stream_key%
echo 按 Ctrl+C 停止推流...
echo.
ffmpeg -re -f lavfi -i testsrc=size=1280x720:rate=30 -f lavfi -i sine=frequency=1000 -c:v libx264 -preset veryfast -b:v 2000k -c:a aac -f flv rtmp://localhost:1935/live/%stream_key%
goto end

:play_stream
echo.
echo 播放测试流
echo ========================================
echo.
set /p stream_key="请输入流密钥 (例如: test): "
if "%stream_key%"=="" set stream_key=test
echo.
echo 正在用 VLC 播放: rtmp://localhost:1935/live/%stream_key%
echo.
echo 如果 VLC 未安装,请手动用以下地址播放:
echo   rtmp://localhost:1935/live/%stream_key%
echo.
start vlc rtmp://localhost:1935/live/%stream_key%
pause
goto end

:list_streams
echo.
echo 活跃的流:
echo ========================================
curl -s http://localhost:8080/stat | grep -A 5 "<name>" | grep -v "^--$"
echo.
echo 完整状态请访问: http://localhost:8080/stat
pause
goto end

:end
