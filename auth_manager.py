"""
YouTube Authentication Manager
Handles OAuth 2.0 authentication flow for YouTube API.
"""

import os
import pickle
from typing import Optional, Dict, Any
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from config import SCOPES, API_SERVICE_NAME, API_VERSION, CREDENTIALS_DIR
from logger import get_logger

logger = get_logger()


class AuthManager:
    """Manages YouTube API authentication."""
    
    def __init__(self):
        self.credentials = None
        self.youtube_service = None
        self.token_path = os.path.join(CREDENTIALS_DIR, "token.pickle")
        
        # Check for both naming conventions (client_secrets.json and client_secret.json)
        self.client_secrets_path = os.path.join(CREDENTIALS_DIR, "client_secrets.json")
        alt_path = os.path.join(CREDENTIALS_DIR, "client_secret.json")
        if not os.path.exists(self.client_secrets_path) and os.path.exists(alt_path):
            self.client_secrets_path = alt_path
        
        # Ensure credentials directory exists
        os.makedirs(CREDENTIALS_DIR, exist_ok=True)
        logger.debug(f"AuthManager initialized. Credentials dir: {CREDENTIALS_DIR}")
        logger.debug(f"Client secrets path: {self.client_secrets_path}")
    
    def is_client_secrets_available(self) -> bool:
        """Check if client secrets file exists."""
        exists = os.path.exists(self.client_secrets_path)
        logger.debug(f"Client secrets available: {exists}")
        return exists
    
    def is_authenticated(self) -> bool:
        """Check if user is already authenticated with valid credentials."""
        logger.debug("Checking authentication status")
        
        if os.path.exists(self.token_path):
            try:
                with open(self.token_path, "rb") as token:
                    self.credentials = pickle.load(token)
                
                if self.credentials and self.credentials.valid:
                    logger.log_auth_event("Valid credentials found")
                    return True
                
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    try:
                        logger.debug("Refreshing expired credentials")
                        self.credentials.refresh(Request())
                        self._save_credentials()
                        logger.log_auth_event("Credentials refreshed successfully")
                        return True
                    except Exception as e:
                        logger.warning(f"Failed to refresh credentials: {e}")
                        return False
            except Exception as e:
                logger.error(f"Error loading credentials: {e}")
                return False
        
        logger.debug("No valid credentials found")
        return False
    
    def authenticate(self) -> bool:
        """
        Perform OAuth 2.0 authentication flow.
        Returns True if successful, False otherwise.
        """
        logger.log_auth_event("Starting authentication flow")
        
        if not self.is_client_secrets_available():
            error_msg = (
                f"Client secrets file not found at {self.client_secrets_path}\n"
                "Please download it from Google Cloud Console and place it in the credentials folder."
            )
            logger.log_auth_event(error_msg, success=False)
            raise FileNotFoundError(error_msg)
        
        try:
            # Check for existing valid credentials
            if self.is_authenticated():
                logger.log_auth_event("Already authenticated")
                return True
            
            # Run OAuth flow
            logger.debug("Running OAuth flow")
            flow = InstalledAppFlow.from_client_secrets_file(
                self.client_secrets_path,
                SCOPES
            )
            
            self.credentials = flow.run_local_server(
                port=8080,
                prompt="consent",
                success_message="Authentication successful! You can close this window."
            )
            
            # Save credentials
            self._save_credentials()
            logger.log_auth_event("Authentication successful")
            
            return True
            
        except Exception as e:
            logger.log_auth_event(f"Authentication failed: {str(e)}", success=False)
            logger.exception("Authentication error details")
            raise Exception(f"Authentication failed: {str(e)}")
    
    def _save_credentials(self):
        """Save credentials to pickle file."""
        try:
            with open(self.token_path, "wb") as token:
                pickle.dump(self.credentials, token)
            logger.debug("Credentials saved successfully")
        except Exception as e:
            logger.error(f"Failed to save credentials: {e}")
    
    def get_youtube_service(self):
        """Get authenticated YouTube service."""
        if not self.credentials:
            if not self.is_authenticated():
                logger.error("Not authenticated when trying to get YouTube service")
                raise Exception("Not authenticated. Please authenticate first.")
        
        if not self.youtube_service:
            logger.debug("Building YouTube service")
            self.youtube_service = build(
                API_SERVICE_NAME,
                API_VERSION,
                credentials=self.credentials
            )
            logger.debug("YouTube service built successfully")
        
        return self.youtube_service
    
    def logout(self):
        """Remove stored credentials."""
        logger.log_auth_event("Logging out")
        if os.path.exists(self.token_path):
            os.remove(self.token_path)
            logger.debug("Token file removed")
        self.credentials = None
        self.youtube_service = None
        logger.log_auth_event("Logged out successfully")
    
    def get_channel_info(self) -> Optional[Dict[str, Any]]:
        """Get authenticated user's channel information."""
        logger.debug("Fetching channel info")
        try:
            youtube = self.get_youtube_service()
            request = youtube.channels().list(
                part="snippet,statistics",
                mine=True
            )
            response = request.execute()
            
            if response.get("items"):
                channel = response["items"][0]
                info = {
                    "title": channel["snippet"]["title"],
                    "description": channel["snippet"].get("description", ""),
                    "thumbnail": channel["snippet"]["thumbnails"]["default"]["url"],
                    "subscriber_count": channel["statistics"].get("subscriberCount", "0"),
                    "video_count": channel["statistics"].get("videoCount", "0"),
                    "view_count": channel["statistics"].get("viewCount", "0")
                }
                logger.info(f"Channel info retrieved: {info['title']}")
                return info
            
            logger.warning("No channel items found in response")
            return None
        except Exception as e:
            logger.error(f"Failed to get channel info: {e}")
            raise Exception(f"Failed to get channel info: {str(e)}")
