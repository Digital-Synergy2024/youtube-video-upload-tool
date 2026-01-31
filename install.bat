@REM filepath: /C:/Users/Administrator/Desktop/youtube-video-upload-tool/install.bat
@echo off
title YouTube Pro Uploader - Install Dependencies
color 0E

echo.
echo ========================================
echo   YouTube Pro Uploader - Installer
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo.
    echo Please install Python 3.8+ from:
    echo https://www.python.org/downloads/
    echo.
    echo Make sure to check "Add Python to PATH" during installation!
    echo.
    pause
    exit /b 1
)

echo [OK] Python found:
python --version
echo.

REM Create virtual environment
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created.
) else (
    echo [OK] Virtual environment already exists.
)
echo.

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip

REM Install requirements
echo.
echo [INFO] Installing dependencies...
echo ----------------------------------------
pip install -r requirements.txt
echo ----------------------------------------
echo.

if %errorlevel% neq 0 (
    echo [ERROR] Installation failed!
    pause
    exit /b 1
)

REM Create credentials folder
if not exist "credentials" (
    echo [INFO] Creating credentials folder...
    mkdir credentials
)

echo.
echo ========================================
echo [SUCCESS] Installation complete!
echo ========================================
echo.
echo Next steps:
echo -----------
echo 1. Get your client_secrets.json from Google Cloud Console
echo 2. Place it in the 'credentials' folder
echo 3. Run 'run.bat' to start the application
echo    OR
echo    Run 'build.bat' to create an .exe file
echo.
pause