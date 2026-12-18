@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
rem p2402 ... p2481 registration solutions are cached. Missing solutions are regenerated.
for %%i in (fitting) do (
 python -m S06.steps.%%i 2402 2482
 if errorlevel 1 exit /b 1
)
for %%i in (ground track ice banks reflect expose wet hem sleet turn) do (
 python -m S06.steps.%%i
 if errorlevel 1 exit /b 1
)
python -m S06.steps.stitch gate check
if errorlevel 1 exit /b 1
python -m S06.steps.geometry
if errorlevel 1 exit /b 1
if not defined BLENDER set "BLENDER=E:\blender\blender.exe"
"%BLENDER%" -b --factory-startup --python-exit-code 1 -P S06\steps\walk.py -- 2422 2444 2463
exit /b %errorlevel%
