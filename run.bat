@echo off
REM One-command launcher for Windows (laptop side).
REM   run.bat webcam [source]   live detection on a webcam or video file
REM   run.bat server            detection server for the robot (port 8000)
REM   run.bat train             download dataset + train (needs ROBOFLOW_API_KEY)
setlocal
cd /d "%~dp0"

if not exist .venv (
  echo ^>^> Creating virtual environment in .venv
  python -m venv .venv || goto :error
)
call .venv\Scripts\activate.bat
if not exist .venv\.installed (
  echo ^>^> Installing requirements ^(first run only^)
  python -m pip install --upgrade pip
  pip install -r requirements.txt || goto :error
  type nul > .venv\.installed
)

if /i "%~1"=="webcam" goto :webcam
if /i "%~1"=="server" ( python Codes\laptop\detection_server.py & goto :eof )
if /i "%~1"=="train"  ( python Codes\laptop\train.py & goto :eof )
echo Usage: run.bat [webcam [source] ^| server ^| train]
goto :eof

:webcam
set SRC=%~2
if "%SRC%"=="" set SRC=0
python Codes\laptop\webcam_demo.py --source "%SRC%"
goto :eof

:error
echo Something went wrong. See the messages above.
exit /b 1
