@echo off
cd /d "D:\remake" || exit /b 1
cd "A Necessary Message" || exit /b 1
set "PYTHONPATH=.tools"
"E:\python\python.exe" download.py
pause
