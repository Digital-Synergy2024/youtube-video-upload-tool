"""
Logging Configuration for YouTube Pro Uploader
Provides centralized logging with file rotation and configurable levels.
"""

import os
import logging
import sys
from logging.handlers import RotatingFileHandler
from datetime import datetime
from typing import Optional


def get_app_dir():
    """Get the application directory (works for both script and exe)."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))


# Log directory
LOG_DIR = os.path.join(get_app_dir(), "logs")
LOG_FILE = os.path.join(LOG_DIR, "youtube_uploader.log")

# Ensure log directory exists
os.makedirs(LOG_DIR, exist_ok=True)


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output."""
    
    COLORS = {
        'DEBUG': '\033[36m',     # Cyan
        'INFO': '\033[32m',      # Green
        'WARNING': '\033[33m',   # Yellow
        'ERROR': '\033[31m',     # Red
        'CRITICAL': '\033[35m',  # Magenta
        'RESET': '\033[0m'       # Reset
    }
    
    def format(self, record):
        log_message = super().format(record)
        if record.levelname in self.COLORS:
            return f"{self.COLORS[record.levelname]}{log_message}{self.COLORS['RESET']}"
        return log_message


class AppLogger:
    """Application logger with file and console handlers."""
    
    _instance: Optional['AppLogger'] = None
    _logger: logging.Logger
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._setup_logger()
        return cls._instance
    
    def _setup_logger(self):
        """Initialize the logger with handlers."""
        self._logger = logging.getLogger("YouTubeProUploader")
        self._logger.setLevel(logging.DEBUG)
        
        # Prevent duplicate handlers
        if self._logger.handlers:
            return
        
        # File handler with rotation (5 MB max, keep 5 backups)
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=5 * 1024 * 1024,  # 5 MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(module)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        
        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_format = ColoredFormatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
        
        self._logger.info("=" * 60)
        self._logger.info(f"YouTube Pro Uploader - Session Started")
        self._logger.info(f"Log file: {LOG_FILE}")
        self._logger.info("=" * 60)
    
    def set_level(self, level: str):
        """Set logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)."""
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        if level.upper() in level_map:
            self._logger.setLevel(level_map[level.upper()])
            for handler in self._logger.handlers:
                if isinstance(handler, logging.StreamHandler) and not isinstance(handler, RotatingFileHandler):
                    handler.setLevel(level_map[level.upper()])
    
    def debug(self, message: str, *args, **kwargs):
        """Log debug message."""
        self._logger.debug(message, *args, **kwargs)
    
    def info(self, message: str, *args, **kwargs):
        """Log info message."""
        self._logger.info(message, *args, **kwargs)
    
    def warning(self, message: str, *args, **kwargs):
        """Log warning message."""
        self._logger.warning(message, *args, **kwargs)
    
    def error(self, message: str, *args, **kwargs):
        """Log error message."""
        self._logger.error(message, *args, **kwargs)
    
    def critical(self, message: str, *args, **kwargs):
        """Log critical message."""
        self._logger.critical(message, *args, **kwargs)
    
    def exception(self, message: str, *args, **kwargs):
        """Log exception with traceback."""
        self._logger.exception(message, *args, **kwargs)
    
    def log_upload_start(self, file_path: str, title: str):
        """Log upload start event."""
        self._logger.info(f"📤 Upload started: '{title}'")
        self._logger.debug(f"File path: {file_path}")
    
    def log_upload_progress(self, progress: int, status: str):
        """Log upload progress."""
        self._logger.debug(f"Upload progress: {progress}% - {status}")
    
    def log_upload_complete(self, video_id: str, title: str = "", upload_time: float = 0):
        """Log upload completion."""
        self._logger.info(f"✅ Upload complete: '{title}' (ID: {video_id})")
    
    def log_upload_error(self, error: str, title: Optional[str] = None):
        """Log upload error."""
        if title:
            self._logger.error(f"❌ Upload failed for '{title}': {error}")
        else:
            self._logger.error(f"❌ Upload failed: {error}")
    
    def log_auth_event(self, event: str, success: bool = True):
        """Log authentication event."""
        if success:
            self._logger.info(f"🔐 Auth: {event}")
        else:
            self._logger.error(f"🔐 Auth failed: {event}")
    
    def log_api_call(self, endpoint: str, method: str = "GET"):
        """Log API call."""
        self._logger.debug(f"📡 API {method}: {endpoint}")
    
    def log_queue_event(self, event: str, queue_size: Optional[int] = None):
        """Log queue event."""
        if queue_size is not None:
            self._logger.info(f"📋 Queue: {event} (Size: {queue_size})")
        else:
            self._logger.info(f"📋 Queue: {event}")


# Global logger instance
logger = AppLogger()


def get_logger() -> AppLogger:
    """Get the global logger instance."""
    return logger
