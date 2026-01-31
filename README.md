<p align="center">
  <h1 align="center">🎮 YouTube Pro Uploader</h1>
  <p align="center">
    <strong>A professional desktop application for uploading videos to YouTube with ease</strong>
  </p>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/CustomTkinter-UI-9B59B6?style=for-the-badge" alt="CustomTkinter">
    <img src="https://img.shields.io/badge/License-MIT-00C853?style=for-the-badge" alt="License">
    <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Platform">
  </p>
</p>

---

## 📸 Screenshots

<details open>
<summary><b>🎬 Upload View</b> - Main upload interface with all video options</summary>
<br>
<p align="center">
  <img src="screenshots/upload.png" alt="Upload View" width="800">
</p>
</details>

<details>
<summary><b>📋 Queue View</b> - Batch upload multiple videos</summary>
<br>
<p align="center">
  <img src="screenshots/queue.png" alt="Queue View" width="800">
</p>
</details>

<details>
<summary><b>📑 Templates View</b> - Save and reuse video settings</summary>
<br>
<p align="center">
  <img src="screenshots/templates.png" alt="Templates View" width="800">
</p>
</details>

<details>
<summary><b>⚙️ Settings View</b> - Customize themes and preferences</summary>
<br>
<p align="center">
  <img src="screenshots/settings.png" alt="Settings View" width="800">
</p>
</details>

<details>
<summary><b>🔐 Setup Guide</b> - Built-in instructions for first-time setup</summary>
<br>
<p align="center">
  <img src="screenshots/setup-guide.png" alt="Setup Guide" width="800">
</p>
</details>

---

## ✨ Features

### 🎬 Upload Features
| Feature | Description |
|---------|-------------|
| 📹 **Video Upload** | Upload any video format supported by YouTube |
| 🎬 **Shorts Support** | Easy shorts upload with automatic #Shorts tagging |
| 🖼️ **Custom Thumbnails** | Upload custom thumbnails for your videos |
| 📝 **Full Metadata** | Title, description, tags, category, and more |
| 🔒 **Privacy Controls** | Public, Private, or Unlisted uploads |
| 📋 **Playlist Integration** | Add videos directly to your playlists |
| 👶 **Kids Content** | COPPA compliance with made-for-kids toggle |
| 📅 **Scheduled Publishing** | Schedule videos to go live at a specific time |

### 🚀 Advanced Features
| Feature | Description |
|---------|-------------|
| 📋 **Upload Queue** | Batch upload multiple videos at once |
| 📑 **Video Templates** | Save and reuse settings for recurring content |
| 🎨 **5 Themes** | Dark Gaming, Dark Minimal, Light Modern, Midnight Blue, Crimson Dark |
| 📊 **Progress Tracking** | Real-time upload progress with speed and ETA |
| 🔄 **Retry Failed** | Easily retry failed uploads from the queue |
| 📝 **Debug Logging** | Comprehensive logs for troubleshooting |

---

## 🚀 Quick Start Guide

### Prerequisites

Before you begin, make sure you have:

- ✅ **Python 3.8 or higher** installed ([Download Python](https://www.python.org/downloads/))
- ✅ **Windows 10/11** (for .exe build)
- ✅ A **Google Account** for YouTube

---

## 📥 Installation

### Step 1: Download the Project

**Option A: Clone with Git**
```bash
git clone https://github.com/Digital-Synergy2024/youtube-video-upload-tool.git
cd youtube-video-upload-tool
```

**Option B: Download ZIP**
1. Click the green **"Code"** button above
2. Select **"Download ZIP"**
3. Extract the ZIP file to your desired location

---

### Step 2: Install Dependencies

**🪟 Windows (Easiest)**

Simply double-click `install.bat` or run:
```cmd
install.bat
```

**🐍 Manual Installation**
```bash
pip install -r requirements.txt
```

---

### Step 3: Set Up Google Cloud Credentials

This is the most important step! Follow these instructions carefully:

<details>
<summary><b>📋 Click here for detailed Google Cloud setup instructions</b></summary>

#### 3.1 Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** at the top → **"New Project"**
3. Enter a project name (e.g., "YouTube Uploader")
4. Click **"Create"**

#### 3.2 Enable the YouTube Data API

1. In your project, go to **"APIs & Services"** → **"Library"**
2. Search for **"YouTube Data API v3"**
3. Click on it and press **"Enable"**

#### 3.3 Configure OAuth Consent Screen

1. Go to **"APIs & Services"** → **"OAuth consent screen"**
2. Select **"External"** and click **"Create"**
3. Fill in the required fields:
   - **App name**: YouTube Uploader (or any name)
   - **User support email**: Your email
   - **Developer contact email**: Your email
4. Click **"Save and Continue"**
5. On the **Scopes** page, click **"Add or Remove Scopes"**
6. Search for and select:
   - `https://www.googleapis.com/auth/youtube.upload`
   - `https://www.googleapis.com/auth/youtube`
7. Click **"Update"** → **"Save and Continue"**
8. On the **Test users** page, click **"Add Users"**
9. Add your Google/YouTube email address
10. Click **"Save and Continue"**

#### 3.4 Create OAuth 2.0 Credentials

1. Go to **"APIs & Services"** → **"Credentials"**
2. Click **"+ Create Credentials"** → **"OAuth client ID"**
3. Select **"Desktop app"** as the application type
4. Give it a name (e.g., "YouTube Uploader Desktop")
5. Click **"Create"**
6. Click **"Download JSON"** to download your credentials file

#### 3.5 Add Credentials to the Project

1. Rename the downloaded file to `client_secret.json`
2. Move it to the `credentials` folder in the project:
   ```
   youtube-video-upload-tool/
   └── credentials/
       └── client_secret.json   ← Put the file here!
   ```

</details>

---

### Step 4: Run the Application

**🪟 Windows**
```cmd
run.bat
```

**🐍 Python**
```bash
python main.py
```

---

### Step 5: Sign In to YouTube

1. Click **"Sign In with Google"** in the app
2. A browser window will open
3. Select your Google account
4. Click **"Continue"** (you may see a warning since the app is in testing mode - this is normal)
5. Grant the required permissions
6. You're all set! 🎉

---

## 📦 Building an Executable (.exe)

Want to create a standalone .exe that doesn't require Python?

### Using build.bat (Recommended)

```cmd
build.bat
```

### Using Python

```bash
python build.py
```

### Output

The executable will be created at:
```
dist/YouTubeProUploader.exe
```

### Distributing the .exe

When sharing the .exe with others:

1. Copy `dist/YouTubeProUploader.exe` to a new folder
2. Create a `credentials` folder next to the .exe
3. Each user must add their own `client_secret.json` to the credentials folder

```
MyFolder/
├── YouTubeProUploader.exe
└── credentials/
    └── client_secret.json   ← User adds their credentials here
```

---

## 🎨 Available Themes

| Theme | Preview | Description |
|-------|---------|-------------|
| 🎮 **Dark Gaming** | Purple accents | Default gaming-inspired dark theme |
| 🌙 **Dark Minimal** | Blue accents | Clean, minimal dark theme |
| ☀️ **Light Modern** | Blue accents | Bright, modern light theme |
| 🌌 **Midnight Blue** | Deep blue | Professional midnight theme |
| ❤️ **Crimson Dark** | Red accents | Bold red on dark theme |

Change themes anytime in **Settings** → **Theme Selection**

---

## 📁 Project Structure

```
youtube-video-upload-tool/
├── 📄 main.py              # Main application entry point
├── 📄 config.py            # Configuration and settings
├── 📄 auth_manager.py      # OAuth 2.0 authentication
├── 📄 uploader.py          # Video upload functionality
├── 📄 upload_queue.py      # Batch upload queue management
├── 📄 templates.py         # Video template system
├── 📄 ui_components.py     # Custom UI components
├── 📄 logger.py            # Logging infrastructure
├── 📄 build.py             # Build script (Python)
├── 📄 build.bat            # Build script (Windows)
├── 📄 install.bat          # Dependency installer
├── 📄 run.bat              # Quick run script
├── 📄 requirements.txt     # Python dependencies
├── 📄 .gitignore           # Git ignore rules
├── 📁 credentials/         # OAuth credentials folder
│   └── .gitkeep
├── 📁 assets/              # Icons and resources
│   └── icon.ico
└── 📁 screenshots/         # Application screenshots
```

---

## 🔧 Troubleshooting

<details>
<summary><b>❌ "Client secrets file not found"</b></summary>

**Solution:**
1. Make sure you downloaded the credentials from Google Cloud Console
2. Rename the file to `client_secret.json` (not `client_secrets.json`)
3. Place it in the `credentials/` folder
4. Check the file isn't inside another folder

</details>

<details>
<summary><b>❌ "Access blocked: This app's request is invalid"</b></summary>

**Solution:**
1. Go to Google Cloud Console → OAuth consent screen
2. Make sure your email is added as a **Test User**
3. If using a different Google account, add that email too

</details>

<details>
<summary><b>❌ "Authentication failed" or "Token expired"</b></summary>

**Solution:**
1. Delete `credentials/token.pickle`
2. Restart the app
3. Sign in again with Google

</details>

<details>
<summary><b>❌ "Daily upload limit exceeded"</b></summary>

**Solution:**
- YouTube API has daily quotas (usually 6 uploads/day for unverified apps)
- Wait 24 hours for the quota to reset
- Or apply for quota increase in Google Cloud Console

</details>

<details>
<summary><b>❌ Build fails with PyInstaller</b></summary>

**Solution:**
1. Update PyInstaller: `pip install --upgrade pyinstaller`
2. Temporarily disable antivirus during build
3. Run as Administrator
4. Delete `build/` and `dist/` folders, then try again

</details>

<details>
<summary><b>❌ App won't start / crashes immediately</b></summary>

**Solution:**
1. Make sure Python 3.8+ is installed
2. Run `pip install -r requirements.txt` again
3. Check the `logs/` folder for error details
4. Try running with: `python main.py` to see error messages

</details>

---

## 📝 Requirements

```
customtkinter>=5.2.1
google-api-python-client>=2.111.0
google-auth-oauthlib>=1.2.0
google-auth-httplib2>=0.2.0
Pillow>=10.1.0
requests>=2.31.0
pyinstaller>=6.3.0
```

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. 💾 Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. 📤 Push to the branch (`git push origin feature/AmazingFeature`)
5. 🔃 Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern Python UI framework
- [Google YouTube Data API](https://developers.google.com/youtube/v3) - YouTube integration
- [PyInstaller](https://pyinstaller.org/) - Executable packaging

---

<p align="center">
  <b>Made with ❤️ By Jarrod Zuvela <BR> for content creators</b>
  <br><br>
  ⭐ Star this repo if you find it helpful! ⭐
</p>

