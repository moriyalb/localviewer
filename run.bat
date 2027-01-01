@echo off
chcp 6501 >nul
rem 前台调试用：带控制台窗口、自动打开浏览器。常驻后台/开机自启请用 service.vbs。
cd /d "%~dp0"
set PY="C:\Users\Administrator\AppData\Local\Programs\Python\Python310\python.exe"
echo 正在启动本地影视库（前台调试模式）...
start "" "http://127.0.0.1:5000"
%PY% app.py
pause
