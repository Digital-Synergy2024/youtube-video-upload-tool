"""
Build Script for YouTube Pro Uploader
Creates a standalone executable using PyInstaller.
"""

import os
import subprocess
import shutil
import sys


def check_dependencies():
    """Check if required packages are installed."""
    try:
        import PyInstaller
        print(f"✅ PyInstaller {PyInstaller.__version__} found")
        return True
    except ImportError:
        print("❌ PyInstaller not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
        return True


def clean_build():
    """Clean previous build artifacts."""
    artifacts = ["build", "dist", "YouTubeProUploader.spec"]
    for artifact in artifacts:
        if os.path.exists(artifact):
            if os.path.isdir(artifact):
                print(f"🧹 Removing {artifact}/...")
                shutil.rmtree(artifact)
            else:
                print(f"🧹 Removing {artifact}...")
                os.remove(artifact)


def create_assets_folder():
    """Create assets folder if it doesn't exist."""
    if not os.path.exists("assets"):
        os.makedirs("assets")
        print("📁 Created assets folder")
    
    # Check for icon
    icon_path = "assets/icon.ico"
    if not os.path.exists(icon_path):
        print("⚠️  No icon.ico found in assets folder. Building without custom icon.")
        return None
    return icon_path


def build():
    """Build the application."""
    print()
    print("=" * 60)
    print("  🚀 YouTube Pro Uploader - Build Script")
    print("=" * 60)
    print()
    
    # Check dependencies
    if not check_dependencies():
        return 1
    
    # Clean previous builds
    print()
    print("📋 Cleaning previous builds...")
    clean_build()
    
    # Create/check assets folder
    icon_path = create_assets_folder()
    
    # Create credentials folder if needed
    if not os.path.exists("credentials"):
        os.makedirs("credentials")
        print("📁 Created credentials folder")
    
    # Build PyInstaller command
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        "--name=YouTubeProUploader",
        "--onefile",
        "--windowed",
        "--add-data=credentials;credentials",
        "--hidden-import=google.auth.transport.requests",
        "--hidden-import=google_auth_oauthlib.flow",
        "--hidden-import=googleapiclient.discovery",
        "--hidden-import=googleapiclient.errors",
        "--hidden-import=PIL._tkinter_finder",
        "--hidden-import=tkinter",
        "--hidden-import=customtkinter",
        "--collect-all=customtkinter",
        "--collect-data=customtkinter",
    ]
    
    # Add icon if available
    if icon_path:
        cmd.append(f"--icon={icon_path}")
        print(f"🎨 Using icon: {icon_path}")
    
    # Add main script
    cmd.append("main.py")
    
    print()
    print("📦 Building executable...")
    print("=" * 60)
    print()
    print(f"Command: {' '.join(cmd)}")
    print()
    
    try:
        result = subprocess.run(cmd, check=True)
        
        print()
        print("=" * 60)
        print("✅ BUILD SUCCESSFUL!")
        print("=" * 60)
        print()
        print(f"📁 Executable: dist/YouTubeProUploader.exe")
        print()
        print("📋 Distribution Checklist:")
        print("   □ Copy 'credentials' folder next to .exe")
        print("   □ Add 'client_secrets.json' to credentials folder")
        print("   □ (Optional) Add custom icon.ico to assets folder")
        print()
        
        return 0
        
    except subprocess.CalledProcessError as e:
        print()
        print("=" * 60)
        print(f"❌ BUILD FAILED!")
        print("=" * 60)
        print(f"Error: {e}")
        print()
        print("💡 Troubleshooting tips:")
        print("   1. Make sure all dependencies are installed: pip install -r requirements.txt")
        print("   2. Try running: pip install --upgrade pyinstaller")
        print("   3. Check if antivirus is blocking the build")
        print()
        return 1


if __name__ == "__main__":
    sys.exit(build())
