@echo off
chcp 6501 >nul
echo 正在停止本地影视库服务...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000 ^| findstr LISTENING') do (
    taskkill /PID %%a /F
)
echo 完成。
pause
