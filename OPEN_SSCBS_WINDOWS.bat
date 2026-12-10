@echo off
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
    echo Python is not on PATH. Open Anaconda Prompt, navigate to this folder, and run python main.py
    pause
    exit /b 1
)
python main.py
if errorlevel 1 (
    echo.
    echo The window could not start. Read the error above.
    echo If dependencies are missing, run: python -m pip install -r requirements.txt
    pause
)
