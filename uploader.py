"""
YouTube Video Uploader
Handles video upload operations with progress tracking.
"""

import os
import time
import httplib2
from typing import Callable, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError

from config import MAX_TITLE_LENGTH, MAX_DESCRIPTION_LENGTH
from logger import get_logger

logger = get_logger()


@dataclass
class UploadProgress:
    """Tracks upload progress with enhanced metrics."""
    progress: float = 0.0
    status: str = "Preparing..."
    video_id: Optional[str] = None
    error: Optional[str] = None
    is_complete: bool = False
    is_cancelled: bool = False
    
    # Enhanced metrics
    bytes_uploaded: int = 0
    total_bytes: int = 0
    upload_speed: float = 0.0  # bytes per second
    eta_seconds: float = 0.0
    start_time: Optional[datetime] = None
    elapsed_seconds: float = 0.0
    
    def get_speed_str(self) -> str:
        """Get human-readable upload speed."""
        if self.upload_speed < 1024:
            return f"{self.upload_speed:.0f} B/s"
        elif self.upload_speed < 1024 * 1024:
            return f"{self.upload_speed / 1024:.1f} KB/s"
        else:
            return f"{self.upload_speed / (1024 * 1024):.1f} MB/s"
    
    def get_eta_str(self) -> str:
        """Get human-readable ETA."""
        if self.eta_seconds <= 0:
            return "Calculating..."
        elif self.eta_seconds < 60:
            return f"{self.eta_seconds:.0f}s"
        elif self.eta_seconds < 3600:
            return f"{self.eta_seconds / 60:.0f}m {self.eta_seconds % 60:.0f}s"
        else:
            hours = int(self.eta_seconds / 3600)
            mins = int((self.eta_seconds % 3600) / 60)
            return f"{hours}h {mins}m"
    
    def get_size_str(self) -> str:
        """Get human-readable file sizes."""
        def fmt(b):
            if b < 1024:
                return f"{b} B"
            elif b < 1024 * 1024:
                return f"{b / 1024:.1f} KB"
            elif b < 1024 * 1024 * 1024:
                return f"{b / (1024 * 1024):.1f} MB"
            else:
                return f"{b / (1024 * 1024 * 1024):.2f} GB"
        return f"{fmt(self.bytes_uploaded)} / {fmt(self.total_bytes)}"


class VideoUploader:
    """Handles YouTube video uploads."""
    
    # Retry settings
    MAX_RETRIES = 10
    RETRIABLE_EXCEPTIONS = (httplib2.HttpLib2Error, IOError)
    RETRIABLE_STATUS_CODES = [500, 502, 503, 504]
    
    def __init__(self, youtube_service):
        self.youtube = youtube_service
        self.current_upload: Optional[UploadProgress] = None
        logger.debug("VideoUploader initialized")
    
    def upload_video(
        self,
        file_path: str,
        title: str,
        description: str,
        tags: list,
        category_id: str,
        privacy_status: str,
        is_shorts: bool = False,
        made_for_kids: bool = False,
        license_type: str = "youtube",
        embeddable: bool = True,
        public_stats_viewable: bool = True,
        publish_at: Optional[str] = None,
        playlist_id: Optional[str] = None,
        thumbnail_path: Optional[str] = None,
        progress_callback: Optional[Callable[[UploadProgress], None]] = None
    ) -> UploadProgress:
        """
        Upload a video to YouTube with all options.
        
        Args:
            file_path: Path to the video file
            title: Video title (max 100 chars)
            description: Video description (max 5000 chars)
            tags: List of tags
            category_id: YouTube category ID
            privacy_status: public, private, or unlisted
            is_shorts: Whether this is a YouTube Short
            made_for_kids: Whether video is made for kids
            license_type: youtube or creativeCommon
            embeddable: Whether video can be embedded
            public_stats_viewable: Whether stats are public
            publish_at: ISO 8601 datetime for scheduled publishing
            playlist_id: Playlist to add video to
            thumbnail_path: Path to custom thumbnail
            progress_callback: Callback function for progress updates
            
        Returns:
            UploadProgress object with final status
        """
        
        progress = UploadProgress()
        progress.start_time = datetime.now()
        self.current_upload = progress
        
        logger.log_upload_start(file_path, title)
        logger.debug(f"Upload params: privacy={privacy_status}, category={category_id}, shorts={is_shorts}")
        
        try:
            # Get file size
            progress.total_bytes = os.path.getsize(file_path)
            logger.debug(f"File size: {progress.total_bytes} bytes")
            
            # Validate inputs
            self._validate_inputs(file_path, title, description, tags)
            
            # Prepare title for shorts
            if is_shorts and not title.lower().startswith("#shorts"):
                title = f"{title} #Shorts"
                logger.debug("Added #Shorts to title")
            
            # Truncate if needed
            title = title[:MAX_TITLE_LENGTH]
            description = description[:MAX_DESCRIPTION_LENGTH]
            
            # Build request body
            body = {
                "snippet": {
                    "title": title,
                    "description": description,
                    "tags": tags,
                    "categoryId": category_id,
                },
                "status": {
                    "privacyStatus": privacy_status,
                    "selfDeclaredMadeForKids": made_for_kids,
                    "license": license_type,
                    "embeddable": embeddable,
                    "publicStatsViewable": public_stats_viewable,
                }
            }
            
            # Add scheduled publish time if provided
            if publish_at and privacy_status == "private":
                body["status"]["publishAt"] = publish_at
            
            # Create media upload object
            media = MediaFileUpload(
                file_path,
                chunksize=1024 * 1024,  # 1MB chunks
                resumable=True
            )
            
            # Create upload request
            progress.status = "Starting upload..."
            if progress_callback:
                progress_callback(progress)
            
            request = self.youtube.videos().insert(
                part="snippet,status",
                body=body,
                media_body=media
            )
            
            # Execute upload with retry logic
            response = self._resumable_upload(request, progress, progress_callback)
            
            if response and not progress.is_cancelled:
                progress.video_id = response["id"]
                progress.status = "Upload complete!"
                progress.progress = 100
                progress.is_complete = True
                
                logger.log_upload_complete(response["id"], title)
                
                # Upload thumbnail if provided
                if thumbnail_path and os.path.exists(thumbnail_path):
                    self._upload_thumbnail(response["id"], thumbnail_path, progress, progress_callback)
                
                # Add to playlist if specified
                if playlist_id:
                    self._add_to_playlist(response["id"], playlist_id, progress, progress_callback)
                
                if progress_callback:
                    progress_callback(progress)
                    
        except Exception as e:
            logger.log_upload_error(str(e), title)
            logger.exception("Upload exception details")
            progress.error = str(e)
            progress.status = f"Error: {str(e)}"
            if progress_callback:
                progress_callback(progress)
        
        return progress
    
    def _validate_inputs(self, file_path: str, title: str, description: str, tags: list):
        """Validate upload inputs."""
        logger.debug(f"Validating inputs for upload")
        
        if not os.path.exists(file_path):
            logger.error(f"Video file not found: {file_path}")
            raise FileNotFoundError(f"Video file not found: {file_path}")
        
        if not title or len(title.strip()) == 0:
            logger.error("Title is required but was empty")
            raise ValueError("Title is required")
        
        if len(title) > MAX_TITLE_LENGTH:
            logger.error(f"Title too long: {len(title)} > {MAX_TITLE_LENGTH}")
            raise ValueError(f"Title must be {MAX_TITLE_LENGTH} characters or less")
        
        if len(description) > MAX_DESCRIPTION_LENGTH:
            logger.error(f"Description too long: {len(description)} > {MAX_DESCRIPTION_LENGTH}")
            raise ValueError(f"Description must be {MAX_DESCRIPTION_LENGTH} characters or less")
        
        logger.debug("Input validation passed")
    
    def _resumable_upload(self, request, progress: UploadProgress, callback):
        """Execute resumable upload with retry logic."""
        response = None
        error = None
        retry = 0
        last_bytes = 0
        last_time = time.time()
        
        logger.debug("Starting resumable upload")
        
        while response is None:
            if progress.is_cancelled:
                logger.warning("Upload cancelled by user")
                progress.status = "Upload cancelled"
                return None
            
            try:
                status, response = request.next_chunk()
                
                if status:
                    current_time = time.time()
                    progress.progress = status.progress() * 100
                    progress.bytes_uploaded = int(status.resumable_progress)
                    
                    # Calculate speed and ETA
                    time_diff = current_time - last_time
                    if time_diff > 0:
                        bytes_diff = progress.bytes_uploaded - last_bytes
                        progress.upload_speed = bytes_diff / time_diff
                        
                        remaining_bytes = progress.total_bytes - progress.bytes_uploaded
                        if progress.upload_speed > 0:
                            progress.eta_seconds = remaining_bytes / progress.upload_speed
                    
                    # Update elapsed time
                    if progress.start_time:
                        progress.elapsed_seconds = (current_time - progress.start_time.timestamp())
                    
                    last_bytes = progress.bytes_uploaded
                    last_time = current_time
                    
                    progress.status = f"Uploading... {progress.progress:.0f}%"
                    logger.log_upload_progress(int(progress.progress), progress.status)
                    
                    if callback:
                        callback(progress)
                        
            except HttpError as e:
                if e.resp.status in self.RETRIABLE_STATUS_CODES:
                    error = f"HTTP error {e.resp.status}: {e.content}"
                    logger.warning(f"Retriable HTTP error: {error}")
                else:
                    logger.error(f"Non-retriable HTTP error: {e.resp.status}")
                    raise
                    
            except self.RETRIABLE_EXCEPTIONS as e:
                error = str(e)
                logger.warning(f"Retriable exception: {error}")
            
            if error:
                retry += 1
                if retry > self.MAX_RETRIES:
                    logger.error(f"Upload failed after {self.MAX_RETRIES} retries")
                    raise Exception(f"Upload failed after {self.MAX_RETRIES} retries: {error}")
                
                sleep_seconds = min(2 ** retry, 64)
                progress.status = f"Retrying in {sleep_seconds} seconds..."
                logger.info(f"Retry {retry}/{self.MAX_RETRIES} in {sleep_seconds}s")
                if callback:
                    callback(progress)
                time.sleep(sleep_seconds)
                error = None
        
        logger.debug("Resumable upload completed successfully")
        return response
    
    def _upload_thumbnail(self, video_id: str, thumbnail_path: str, progress: UploadProgress, callback):
        """Upload custom thumbnail for video."""
        logger.debug(f"Uploading thumbnail: {thumbnail_path}")
        try:
            progress.status = "Uploading thumbnail..."
            if callback:
                callback(progress)
            
            self.youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail_path)
            ).execute()
            
            logger.info(f"Thumbnail uploaded for video {video_id}")
            progress.status = "Thumbnail uploaded!"
            if callback:
                callback(progress)
                
        except Exception as e:
            logger.error(f"Thumbnail upload failed: {e}")
            progress.status = f"Thumbnail upload failed: {str(e)}"
            if callback:
                callback(progress)
    
    def _add_to_playlist(self, video_id: str, playlist_id: str, progress: UploadProgress, callback):
        """Add video to a playlist."""
        logger.debug(f"Adding video {video_id} to playlist {playlist_id}")
        try:
            progress.status = "Adding to playlist..."
            if callback:
                callback(progress)
            
            self.youtube.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": playlist_id,
                        "resourceId": {
                            "kind": "youtube#video",
                            "videoId": video_id
                        }
                    }
                }
            ).execute()
            
            logger.info(f"Video {video_id} added to playlist {playlist_id}")
            progress.status = "Added to playlist!"
            if callback:
                callback(progress)
                
        except Exception as e:
            logger.error(f"Failed to add to playlist: {e}")
            progress.status = f"Failed to add to playlist: {str(e)}"
            if callback:
                callback(progress)
    
    def cancel_upload(self):
        """Cancel current upload."""
        if self.current_upload:
            logger.warning("Upload cancellation requested")
            self.current_upload.is_cancelled = True
    
    def get_playlists(self) -> list:
        """Get user's playlists."""
        logger.debug("Fetching user playlists")
        try:
            playlists = []
            request = self.youtube.playlists().list(
                part="snippet",
                mine=True,
                maxResults=50
            )
            
            while request:
                response = request.execute()
                for item in response.get("items", []):
                    playlists.append({
                        "id": item["id"],
                        "title": item["snippet"]["title"]
                    })
                request = self.youtube.playlists().list_next(request, response)
            
            logger.info(f"Found {len(playlists)} playlists")
            return playlists
            
        except Exception as e:
            logger.error(f"Failed to get playlists: {e}")
            raise Exception(f"Failed to get playlists: {str(e)}")
