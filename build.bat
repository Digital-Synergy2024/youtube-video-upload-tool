@echo off
title YouTube Pro Uploader - Build Script
color 0A

echo.
echo ============================================================
echo   YouTube Pro Uploader - Build Script v1.0.0
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo [INFO] Python found:
python --version
echo.

REM Create required folders
if not exist "credentials" (
    echo [INFO] Creating credentials folder...
    mkdir credentials
)

if not exist "assets" (
    echo [INFO] Creating assets folder...
    mkdir assets
)

if not exist "logs" (
    echo [INFO] Creating logs folder...
    mkdir logs
)

REM Check for virtual environment
if not exist "venv" (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created.
    echo.
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip >nul 2>&1

REM Install requirements
echo [INFO] Installing requirements...
echo.
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Failed to install requirements!
    pause
    exit /b 1
)
echo.
echo [OK] Requirements installed successfully.
echo.

REM Install PyInstaller if not present
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing PyInstaller...
    pip install pyinstaller
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install PyInstaller!
        pause
        exit /b 1
    )
)

REM Clean previous builds
echo [INFO] Cleaning previous builds...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "YouTubeProUploader.spec" del /q YouTubeProUploader.spec
echo [OK] Cleaned.
echo.

REM Check for icon
set ICON_ARG=
if exist "assets\icon.ico" (
    echo [INFO] Custom icon found!
    set ICON_ARG=--icon=assets\icon.ico
) else (
    echo [INFO] No custom icon found, building without icon.
)
echo.

REM Build the executable
echo [INFO] Building executable...
echo ============================================================
echo.

pyinstaller ^
    --noconfirm ^
    --clean ^
    --name="YouTubeProUploader" ^
    --onefile ^
    --windowed ^
    --add-data="credentials;credentials" ^
    --hidden-import=google.auth.transport.requests ^
    --hidden-import=google_auth_oauthlib.flow ^
    --hidden-import=googleapiclient.discovery ^
    --hidden-import=googleapiclient.errors ^
    --hidden-import=PIL._tkinter_finder ^
    --hidden-import=tkinter ^
    --hidden-import=customtkinter ^
    --collect-all=customtkinter ^
    --collect-data=customtkinter ^
    %ICON_ARG% ^
    main.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Build failed!
    echo.
    echo Troubleshooting tips:
    echo   1. Make sure all dependencies are installed
    echo   2. Try: pip install --upgrade pyinstaller
    echo   3. Check if antivirus is blocking the build
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo [SUCCESS] Build completed successfully!
echo ============================================================
echo.
echo Executable location: dist\YouTubeProUploader.exe
echo.
echo DISTRIBUTION CHECKLIST:
echo ========================
echo [ ] Copy 'credentials' folder next to the .exe
echo [ ] Add your 'client_secrets.json' to credentials folder
echo [ ] (Optional) Copy 'assets' folder for icons/resources
echo.
echo The executable is ready to run!
echo.

REM Ask if user wants to open dist folder
set /p openFolder="Open output folder? (Y/N): "
if /i "%openFolder%"=="Y" (
    explorer dist
)

echo.
echo Press any key to exit...
pause >nul
