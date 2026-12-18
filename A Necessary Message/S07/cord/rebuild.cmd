@echo off
setlocal
cd /d "%~dp0..\.."
set "PYTHONPATH=.tools"
set "PYTHONUTF8=1"
set "OPENBLAS_NUM_THREADS=1"
for %%i in (study calibrate pan rails tailor pigments) do (
 python -m S07.cord.%%i
 if errorlevel 1 exit /b 1
)
python -m S07.cord.knots extract bake
if errorlevel 1 exit /b 1
python -m S07.cord.erosion measure
if errorlevel 1 exit /b 1
python -m S07.cord.surface
if errorlevel 1 exit /b 1
python -m S07.cord.press gate lens pack check
if errorlevel 1 exit /b 1
python -m S07.cord.loom_data
if errorlevel 1 exit /b 1
if not defined BLENDER set "BLENDER=E:\blender\blender.exe"
"%BLENDER%" -b --factory-startup --python-exit-code 1 -P S07\cord\loom.py -- 2694 2758 2804 2820 2856
exit /b %errorlevel%
