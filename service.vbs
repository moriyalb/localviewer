' 本地影视库常驻启动器：无窗口后台运行 pythonw
Option Explicit
Dim sh, appDir, pyw
Set sh = CreateObject("WScript.Shell")
appDir = "C:\Users\Administrator\Doubao\chats\2027-01-01\new-chat\movie_library"
pyw = "C:\Users\Administrator\AppData\Local\Programs\Python\Python310\pythonw.exe"
sh.CurrentDirectory = appDir
sh.Run """" & pyw & """ """ & appDir & "\app.py""", 0, False
