@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Create the virtual environment and install requirements.txt first.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m src.app.main
if errorlevel 1 pause
