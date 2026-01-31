"""
Upload Queue Manager
Handles multi-video batch upload queue with progress tracking.
"""

import threading
import queue
from typing import Callable, Optional, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid

from uploader import VideoUploader, UploadProgress
from logger import get_logger

logger = get_logger()


class QueueItemStatus(Enum):
    """Upload queue item status."""
    PENDING = "pending"
    UPLOADING = "uploading"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


@dataclass
class QueueItem:
    """Represents a single item in the upload queue."""
    id: str
    file_path: str
    title: str
    description: str
    tags: List[str]
    category_id: str
    privacy_status: str
    is_shorts: bool = False
    made_for_kids: bool = False
    license_type: str = "youtube"
    embeddable: bool = True
    public_stats_viewable: bool = True
    publish_at: Optional[str] = None
    playlist_id: Optional[str] = None
    thumbnail_path: Optional[str] = None
    
    # Status tracking
    status: QueueItemStatus = QueueItemStatus.PENDING
    progress: float = 0.0
    video_id: Optional[str] = None
    error: Optional[str] = None
    upload_speed: float = 0.0
    eta_seconds: float = 0.0
    
    # Timing
    added_at: str = ""
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = str(uuid.uuid4())[:8]
        if not self.added_at:
            self.added_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "file_path": self.file_path,
            "title": self.title,
            "status": self.status.value,
            "progress": self.progress,
            "video_id": self.video_id,
            "error": self.error,
            "added_at": self.added_at,
            "completed_at": self.completed_at
        }


class UploadQueue:
    """Manages a queue of video uploads."""
    
    def __init__(self, uploader: VideoUploader):
        self.uploader = uploader
        self.items: Dict[str, QueueItem] = {}
        self.order: List[str] = []  # Maintains order
        
        self._queue = queue.Queue()
        self._is_running = False
        self._is_paused = False
        self._current_item: Optional[QueueItem] = None
        self._worker_thread: Optional[threading.Thread] = None
        
        self._on_item_update: Optional[Callable[[QueueItem], None]] = None
        self._on_queue_complete: Optional[Callable[[], None]] = None
        self._on_all_complete: Optional[Callable[[List[QueueItem]], None]] = None
        
        logger.debug("UploadQueue initialized")
    
    def set_callbacks(
        self,
        on_item_update: Optional[Callable[[QueueItem], None]] = None,
        on_queue_complete: Optional[Callable[[], None]] = None,
        on_all_complete: Optional[Callable[[List[QueueItem]], None]] = None
    ):
        """Set callback functions for queue events."""
        self._on_item_update = on_item_update
        self._on_queue_complete = on_queue_complete
        self._on_all_complete = on_all_complete
    
    def add_item(
        self,
        file_path: str,
        title: str,
        description: str = "",
        tags: Optional[List[str]] = None,
        category_id: str = "20",
        privacy_status: str = "private",
        is_shorts: bool = False,
        made_for_kids: bool = False,
        license_type: str = "youtube",
        embeddable: bool = True,
        public_stats_viewable: bool = True,
        publish_at: Optional[str] = None,
        playlist_id: Optional[str] = None,
        thumbnail_path: Optional[str] = None
    ) -> QueueItem:
        """Add a video to the upload queue."""
        item = QueueItem(
            id=str(uuid.uuid4())[:8],
            file_path=file_path,
            title=title,
            description=description,
            tags=tags or [],
            category_id=category_id,
            privacy_status=privacy_status,
            is_shorts=is_shorts,
            made_for_kids=made_for_kids,
            license_type=license_type,
            embeddable=embeddable,
            public_stats_viewable=public_stats_viewable,
            publish_at=publish_at,
            playlist_id=playlist_id,
            thumbnail_path=thumbnail_path
        )
        
        self.items[item.id] = item
        self.order.append(item.id)
        self._queue.put(item.id)
        
        logger.log_queue_event(f"Added: {title}", self.pending_count)
        
        if self._on_item_update:
            self._on_item_update(item)
        
        return item
    
    def remove_item(self, item_id: str) -> bool:
        """Remove an item from the queue."""
        if item_id not in self.items:
            return False
        
        item = self.items[item_id]
        
        # Can only remove pending items
        if item.status != QueueItemStatus.PENDING:
            logger.warning(f"Cannot remove non-pending item: {item_id}")
            return False
        
        # Remove from order list
        if item_id in self.order:
            self.order.remove(item_id)
        
        del self.items[item_id]
        logger.log_queue_event(f"Removed: {item.title}", self.pending_count)
        return True
    
    def move_item(self, item_id: str, new_position: int) -> bool:
        """Move an item to a new position in the queue."""
        if item_id not in self.order:
            return False
        
        current_pos = self.order.index(item_id)
        self.order.remove(item_id)
        self.order.insert(new_position, item_id)
        
        logger.debug(f"Moved item {item_id} from {current_pos} to {new_position}")
        return True
    
    def start(self):
        """Start processing the queue."""
        if self._is_running:
            logger.warning("Queue already running")
            return
        
        self._is_running = True
        self._is_paused = False
        self._worker_thread = threading.Thread(target=self._process_queue, daemon=True)
        self._worker_thread.start()
        logger.log_queue_event("Queue started", self.pending_count)
    
    def pause(self):
        """Pause queue processing (current upload continues)."""
        self._is_paused = True
        logger.log_queue_event("Queue paused")
    
    def resume(self):
        """Resume queue processing."""
        self._is_paused = False
        logger.log_queue_event("Queue resumed", self.pending_count)
    
    def stop(self):
        """Stop queue processing."""
        self._is_running = False
        if self._current_item:
            self.uploader.cancel_upload()
        logger.log_queue_event("Queue stopped")
    
    def cancel_item(self, item_id: str) -> bool:
        """Cancel a specific item."""
        if item_id not in self.items:
            return False
        
        item = self.items[item_id]
        
        if item.status == QueueItemStatus.UPLOADING:
            self.uploader.cancel_upload()
        
        item.status = QueueItemStatus.CANCELLED
        
        if self._on_item_update:
            self._on_item_update(item)
        
        logger.log_queue_event(f"Cancelled: {item.title}")
        return True
    
    def retry_item(self, item_id: str) -> bool:
        """Retry a failed item."""
        if item_id not in self.items:
            return False
        
        item = self.items[item_id]
        
        if item.status not in [QueueItemStatus.FAILED, QueueItemStatus.CANCELLED]:
            return False
        
        item.status = QueueItemStatus.PENDING
        item.progress = 0.0
        item.error = None
        item.video_id = None
        
        self._queue.put(item_id)
        
        if self._on_item_update:
            self._on_item_update(item)
        
        logger.log_queue_event(f"Retry: {item.title}", self.pending_count)
        return True
    
    def _process_queue(self):
        """Worker thread to process queue items."""
        logger.debug("Queue worker started")
        
        while self._is_running:
            # Check for pause
            while self._is_paused and self._is_running:
                import time
                time.sleep(0.5)
            
            if not self._is_running:
                break
            
            try:
                item_id = self._queue.get(timeout=1)
            except queue.Empty:
                # Check if all items are complete
                if self.pending_count == 0 and self._current_item is None:
                    if self._on_queue_complete:
                        self._on_queue_complete()
                    if self._on_all_complete:
                        self._on_all_complete(list(self.items.values()))
                    self._is_running = False
                continue
            
            if item_id not in self.items:
                continue
            
            item = self.items[item_id]
            
            # Skip if not pending
            if item.status != QueueItemStatus.PENDING:
                continue
            
            self._current_item = item
            self._upload_item(item)
            self._current_item = None
        
        logger.debug("Queue worker stopped")
    
    def _upload_item(self, item: QueueItem):
        """Upload a single queue item."""
        item.status = QueueItemStatus.UPLOADING
        item.started_at = datetime.now().isoformat()
        
        logger.info(f"Starting queue upload: {item.title}")
        
        if self._on_item_update:
            self._on_item_update(item)
        
        def progress_callback(progress: UploadProgress):
            item.progress = progress.progress
            item.upload_speed = progress.upload_speed
            item.eta_seconds = progress.eta_seconds
            
            if progress.is_cancelled:
                item.status = QueueItemStatus.CANCELLED
            elif progress.error:
                item.status = QueueItemStatus.FAILED
                item.error = progress.error
            
            if self._on_item_update:
                self._on_item_update(item)
        
        try:
            result = self.uploader.upload_video(
                file_path=item.file_path,
                title=item.title,
                description=item.description,
                tags=item.tags,
                category_id=item.category_id,
                privacy_status=item.privacy_status,
                is_shorts=item.is_shorts,
                made_for_kids=item.made_for_kids,
                license_type=item.license_type,
                embeddable=item.embeddable,
                public_stats_viewable=item.public_stats_viewable,
                publish_at=item.publish_at,
                playlist_id=item.playlist_id,
                thumbnail_path=item.thumbnail_path,
                progress_callback=progress_callback
            )
            
            if result.is_complete and result.video_id:
                item.status = QueueItemStatus.COMPLETED
                item.video_id = result.video_id
                item.progress = 100.0
                logger.log_upload_complete(result.video_id, item.title)
            elif result.is_cancelled:
                item.status = QueueItemStatus.CANCELLED
            elif result.error:
                item.status = QueueItemStatus.FAILED
                item.error = result.error
                logger.log_upload_error(result.error, item.title)
            
        except Exception as e:
            item.status = QueueItemStatus.FAILED
            item.error = str(e)
            logger.exception(f"Queue upload error: {item.title}")
        
        item.completed_at = datetime.now().isoformat()
        
        if self._on_item_update:
            self._on_item_update(item)
    
    @property
    def pending_count(self) -> int:
        """Get count of pending items."""
        return sum(1 for item in self.items.values() 
                   if item.status == QueueItemStatus.PENDING)
    
    @property
    def completed_count(self) -> int:
        """Get count of completed items."""
        return sum(1 for item in self.items.values() 
                   if item.status == QueueItemStatus.COMPLETED)
    
    @property
    def failed_count(self) -> int:
        """Get count of failed items."""
        return sum(1 for item in self.items.values() 
                   if item.status == QueueItemStatus.FAILED)
    
    @property
    def total_count(self) -> int:
        """Get total item count."""
        return len(self.items)
    
    @property
    def is_running(self) -> bool:
        """Check if queue is running."""
        return self._is_running
    
    @property
    def is_paused(self) -> bool:
        """Check if queue is paused."""
        return self._is_paused
    
    @property
    def current_item(self) -> Optional[QueueItem]:
        """Get currently uploading item."""
        return self._current_item
    
    def get_items_by_status(self, status: QueueItemStatus) -> List[QueueItem]:
        """Get items by status."""
        return [item for item in self.items.values() if item.status == status]
    
    def get_ordered_items(self) -> List[QueueItem]:
        """Get all items in order."""
        return [self.items[item_id] for item_id in self.order if item_id in self.items]
    
    def clear_completed(self):
        """Remove all completed items from the queue."""
        to_remove = [
            item_id for item_id, item in self.items.items()
            if item.status in [QueueItemStatus.COMPLETED, QueueItemStatus.CANCELLED]
        ]
        
        for item_id in to_remove:
            if item_id in self.order:
                self.order.remove(item_id)
            del self.items[item_id]
        
        logger.log_queue_event(f"Cleared {len(to_remove)} completed items", self.pending_count)
    
    def clear_all(self):
        """Clear all items from the queue."""
        if self._is_running:
            self.stop()
        
        self.items.clear()
        self.order.clear()
        
        # Clear the queue
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break
        
        logger.log_queue_event("Queue cleared")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get queue statistics."""
        return {
            "total": self.total_count,
            "pending": self.pending_count,
            "completed": self.completed_count,
            "failed": self.failed_count,
            "is_running": self._is_running,
            "is_paused": self._is_paused
        }
