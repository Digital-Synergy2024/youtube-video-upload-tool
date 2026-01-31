"""
YouTube Upload Tool Configuration
Contains all constants, categories, and configuration settings.
"""

import os
import sys
import json
from typing import Dict, Any

# Application Settings
APP_NAME = "YouTube Pro Uploader"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Jarrod Zuvela"

# Paths - Handle both script and frozen (PyInstaller) execution
def get_app_dir():
    """Get the application directory (works for both script and exe)."""
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        return os.path.dirname(sys.executable)
    else:
        # Running as script
        return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_app_dir()
CREDENTIALS_DIR = os.path.join(BASE_DIR, "credentials")
CONFIG_FILE = os.path.join(BASE_DIR, "user_config.json")
TEMPLATES_FILE = os.path.join(BASE_DIR, "templates.json")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# YouTube API Settings
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.force-ssl"
]

API_SERVICE_NAME = "youtube"
API_VERSION = "v3"

# YouTube Video Categories (ID: Name)
VIDEO_CATEGORIES = {
    "1": "Film & Animation",
    "2": "Autos & Vehicles",
    "10": "Music",
    "15": "Pets & Animals",
    "17": "Sports",
    "18": "Short Movies",
    "19": "Travel & Events",
    "20": "Gaming",
    "21": "Videoblogging",
    "22": "People & Blogs",
    "23": "Comedy",
    "24": "Entertainment",
    "25": "News & Politics",
    "26": "Howto & Style",
    "27": "Education",
    "28": "Science & Technology",
    "29": "Nonprofits & Activism",
    "30": "Movies",
    "31": "Anime/Animation",
    "32": "Action/Adventure",
    "33": "Classics",
    "34": "Comedy",
    "35": "Documentary",
    "36": "Drama",
    "37": "Family",
    "38": "Foreign",
    "39": "Horror",
    "40": "Sci-Fi/Fantasy",
    "41": "Thriller",
    "42": "Shorts",
    "43": "Shows",
    "44": "Trailers"
}

# Privacy Status Options
PRIVACY_OPTIONS = ["public", "private", "unlisted"]

# License Options
LICENSE_OPTIONS = {
    "youtube": "Standard YouTube License",
    "creativeCommon": "Creative Commons - Attribution"
}

# Default Gaming Category
DEFAULT_CATEGORY = "20"  # Gaming

# Video Quality Settings
MAX_TITLE_LENGTH = 100
MAX_DESCRIPTION_LENGTH = 5000
MAX_TAGS_LENGTH = 500

# Supported Video Formats
SUPPORTED_VIDEO_FORMATS = [
    ("Video Files", "*.mp4 *.mov *.avi *.wmv *.flv *.webm *.mkv *.3gp *.mpeg *.mpg"),
    ("MP4 Files", "*.mp4"),
    ("MOV Files", "*.mov"),
    ("AVI Files", "*.avi"),
    ("All Files", "*.*")
]

# Supported Thumbnail Formats
SUPPORTED_THUMBNAIL_FORMATS = [
    ("Image Files", "*.jpg *.jpeg *.png *.gif *.bmp"),
    ("JPEG Files", "*.jpg *.jpeg"),
    ("PNG Files", "*.png"),
    ("All Files", "*.*")
]

# Shorts Settings
SHORTS_MAX_DURATION = 60  # seconds
SHORTS_ASPECT_RATIO = "9:16"

# =============================================================================
# THEME CONFIGURATION
# =============================================================================

# Available Themes
THEMES = {
    "dark_gaming": {
        "name": "Dark Gaming",
        "appearance": "dark",
        "bg_dark": "#1a1a2e",
        "bg_medium": "#16213e",
        "bg_light": "#0f3460",
        "accent": "#e94560",
        "accent_hover": "#ff6b6b",
        "text_primary": "#ffffff",
        "text_secondary": "#a0a0a0",
        "success": "#00ff88",
        "warning": "#ffcc00",
        "error": "#ff4444",
        "youtube_red": "#FF0000",
        "border": "#2a2a4e",
        "input_bg": "#1e1e3f",
        "card_bg": "#16213e",
        "gradient_start": "#1a1a2e",
        "gradient_end": "#0f3460"
    },
    "dark_minimal": {
        "name": "Dark Minimal",
        "appearance": "dark",
        "bg_dark": "#121212",
        "bg_medium": "#1e1e1e",
        "bg_light": "#2d2d2d",
        "accent": "#bb86fc",
        "accent_hover": "#d4a5ff",
        "text_primary": "#ffffff",
        "text_secondary": "#b3b3b3",
        "success": "#03dac6",
        "warning": "#ffb74d",
        "error": "#cf6679",
        "youtube_red": "#FF0000",
        "border": "#3d3d3d",
        "input_bg": "#2a2a2a",
        "card_bg": "#1e1e1e",
        "gradient_start": "#121212",
        "gradient_end": "#1e1e1e"
    },
    "light_modern": {
        "name": "Light Modern",
        "appearance": "light",
        "bg_dark": "#f5f5f7",
        "bg_medium": "#ffffff",
        "bg_light": "#e8e8ed",
        "accent": "#007aff",
        "accent_hover": "#0056b3",
        "text_primary": "#1d1d1f",
        "text_secondary": "#6e6e73",
        "success": "#34c759",
        "warning": "#ff9500",
        "error": "#ff3b30",
        "youtube_red": "#FF0000",
        "border": "#d1d1d6",
        "input_bg": "#ffffff",
        "card_bg": "#ffffff",
        "gradient_start": "#f5f5f7",
        "gradient_end": "#e8e8ed"
    },
    "midnight_blue": {
        "name": "Midnight Blue",
        "appearance": "dark",
        "bg_dark": "#0a1628",
        "bg_medium": "#102a43",
        "bg_light": "#1a365d",
        "accent": "#48bb78",
        "accent_hover": "#68d391",
        "text_primary": "#f7fafc",
        "text_secondary": "#a0aec0",
        "success": "#48bb78",
        "warning": "#ed8936",
        "error": "#fc8181",
        "youtube_red": "#FF0000",
        "border": "#2d4a6f",
        "input_bg": "#0d2137",
        "card_bg": "#102a43",
        "gradient_start": "#0a1628",
        "gradient_end": "#1a365d"
    },
    "crimson_dark": {
        "name": "Crimson Dark",
        "appearance": "dark",
        "bg_dark": "#1a0a0a",
        "bg_medium": "#2d1515",
        "bg_light": "#3d1f1f",
        "accent": "#dc143c",
        "accent_hover": "#ff2d55",
        "text_primary": "#ffffff",
        "text_secondary": "#c0a0a0",
        "success": "#00cc66",
        "warning": "#ffaa00",
        "error": "#ff4444",
        "youtube_red": "#FF0000",
        "border": "#4d2929",
        "input_bg": "#2a1010",
        "card_bg": "#2d1515",
        "gradient_start": "#1a0a0a",
        "gradient_end": "#3d1f1f"
    }
}

# Default theme
DEFAULT_THEME = "dark_gaming"

# Current colors - will be updated when theme changes
COLORS = THEMES[DEFAULT_THEME].copy()

def get_theme(theme_name: str) -> Dict[str, Any]:
    """Get theme colors by name."""
    return THEMES.get(theme_name, THEMES[DEFAULT_THEME])

def set_theme(theme_name: str) -> Dict[str, Any]:
    """Set current theme and return colors."""
    global COLORS
    if theme_name in THEMES:
        COLORS = THEMES[theme_name].copy()
    return COLORS

def get_available_themes() -> list:
    """Get list of available theme names."""
    return [(key, THEMES[key]["name"]) for key in THEMES.keys()]

# =============================================================================
# DEFAULT USER CONFIGURATION
# =============================================================================

DEFAULT_USER_CONFIG = {
    "default_category": DEFAULT_CATEGORY,
    "default_privacy": "private",
    "theme": DEFAULT_THEME,
    "accent_color": None,  # Custom accent color override
    "enable_sounds": True,
    "auto_add_shorts_tag": True,
    "remember_last_playlist": True,
    "last_playlist_id": None,
    "upload_history_enabled": True,
    "max_history_items": 100,
    "debug_mode": False,
    "log_level": "INFO"
}

def load_user_config() -> Dict[str, Any]:
    """Load user configuration from file."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
                # Merge with defaults to ensure all keys exist
                return {**DEFAULT_USER_CONFIG, **config}
        except Exception:
            pass
    return DEFAULT_USER_CONFIG.copy()

def save_user_config(config: Dict[str, Any]) -> bool:
    """Save user configuration to file."""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception:
        return False

def create_default_config():
    """Create default configuration file if it doesn't exist."""
    if not os.path.exists(CONFIG_FILE):
        save_user_config(DEFAULT_USER_CONFIG)

# Ensure directories exist
os.makedirs(CREDENTIALS_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)
