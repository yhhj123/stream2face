@echo off
echo ========================================
echo FFplay RTMP 流播放器
echo ========================================
echo.
set /p stream_key="请输入流密钥 (默认: test): "
if "%stream_key%"=="" set stream_key=test

echo.
echo 正在播放: rtmp://localhost:1935/live/%stream_key%
echo.
echo 快捷键:
echo   Q - 退出
echo   F - 全屏
echo   P - 暂停/播放
echo.

ffplay -fflags nobuffer -flags low_delay -framedrop rtmp://localhost:1935/live/%stream_key%
