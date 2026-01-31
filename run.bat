@REM filepath: /C:/Users/Administrator/Desktop/youtube-video-upload-tool/run.bat
@echo off
title YouTube Pro Uploader
color 0B

echo.
echo ========================================
echo   YouTube Pro Uploader - Run Script
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo [INFO] Virtual environment not found.
    echo [INFO] Please run build.bat first to set up the environment.
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Check if requirements are installed
pip show customtkinter >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing requirements...
    pip install -r requirements.txt
)

REM Run the application
echo [INFO] Starting YouTube Pro Uploader...
echo.
python main.py

REM Deactivate on exit
deactivate