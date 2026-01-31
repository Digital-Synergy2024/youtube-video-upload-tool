"""
Video Templates Manager
Handles saving and loading of video metadata templates.
"""

import os
import json
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, asdict, field

from config import TEMPLATES_FILE
from logger import get_logger

logger = get_logger()


@dataclass
class VideoTemplate:
    """Video metadata template."""
    id: str
    name: str
    description_template: str
    tags: List[str] = field(default_factory=list)
    category_id: str = "20"  # Default to Gaming
    privacy_status: str = "private"
    is_shorts: bool = False
    made_for_kids: bool = False
    license_type: str = "youtube"
    embeddable: bool = True
    public_stats_viewable: bool = True
    playlist_id: Optional[str] = None
    created_at: str = ""
    updated_at: str = ""
    use_count: int = 0
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = self.created_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert template to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VideoTemplate':
        """Create template from dictionary."""
        return cls(**data)


class TemplateManager:
    """Manages video metadata templates."""
    
    def __init__(self):
        self.templates: Dict[str, VideoTemplate] = {}
        self._load_templates()
    
    def _load_templates(self):
        """Load templates from file."""
        logger.debug("Loading templates")
        if os.path.exists(TEMPLATES_FILE):
            try:
                with open(TEMPLATES_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for template_id, template_data in data.items():
                        self.templates[template_id] = VideoTemplate.from_dict(template_data)
                logger.info(f"Loaded {len(self.templates)} templates")
            except Exception as e:
                logger.error(f"Failed to load templates: {e}")
                self.templates = {}
        else:
            # Create default templates
            self._create_default_templates()
    
    def _create_default_templates(self):
        """Create default starter templates."""
        logger.debug("Creating default templates")
        
        defaults = [
            VideoTemplate(
                id="gaming_video",
                name="🎮 Gaming Video",
                description_template="""Check out this gameplay!

🎮 Game: [Game Name]
📅 Recorded: [Date]

━━━━━━━━━━━━━━━━━━━━━━━━
📌 TIMESTAMPS
00:00 - Intro
00:30 - Gameplay Start

━━━━━━━━━━━━━━━━━━━━━━━━
🔔 Subscribe for more gaming content!

#gaming #gameplay #gamer""",
                tags=["gaming", "gameplay", "gamer", "videogames"],
                category_id="20",
                privacy_status="private"
            ),
            VideoTemplate(
                id="youtube_short",
                name="📱 YouTube Short",
                description_template="""Quick gaming moment! 🎮

#Shorts #Gaming #Viral""",
                tags=["Shorts", "gaming", "viral", "shorts"],
                category_id="20",
                privacy_status="public",
                is_shorts=True
            ),
            VideoTemplate(
                id="tutorial",
                name="📚 Tutorial/Guide",
                description_template="""In this tutorial, I'll show you how to [topic].

📋 WHAT YOU'LL LEARN
• Point 1
• Point 2
• Point 3

━━━━━━━━━━━━━━━━━━━━━━━━
📌 TIMESTAMPS
00:00 - Introduction
01:00 - Getting Started
05:00 - Step by Step Guide
10:00 - Tips & Tricks
15:00 - Conclusion

━━━━━━━━━━━━━━━━━━━━━━━━
📦 RESOURCES
• Link 1
• Link 2

🔔 Don't forget to subscribe for more tutorials!

#tutorial #howto #guide""",
                tags=["tutorial", "howto", "guide", "education"],
                category_id="27",
                privacy_status="private"
            ),
            VideoTemplate(
                id="vlog",
                name="🎬 Vlog",
                description_template="""Thanks for watching today's vlog!

━━━━━━━━━━━━━━━━━━━━━━━━
📍 Location: [Location]
📅 Date: [Date]

━━━━━━━━━━━━━━━━━━━━━━━━
🔔 Subscribe and turn on notifications!

📱 Follow me:
• Instagram: @yourhandle
• Twitter: @yourhandle
• TikTok: @yourhandle

#vlog #dailyvlog #lifestyle""",
                tags=["vlog", "daily", "lifestyle"],
                category_id="22",
                privacy_status="private"
            ),
            VideoTemplate(
                id="music_video",
                name="🎵 Music/Cover",
                description_template="""🎵 [Song Title] - [Artist]

━━━━━━━━━━━━━━━━━━━━━━━━
🎤 Performed by: [Your Name]
🎸 Produced by: [Producer]

━━━━━━━━━━━━━━━━━━━━━━━━
📱 FOLLOW ME
• Spotify: [Link]
• Apple Music: [Link]
• SoundCloud: [Link]

#music #cover #singer #musician""",
                tags=["music", "cover", "singer", "musician"],
                category_id="10",
                privacy_status="private"
            )
        ]
        
        for template in defaults:
            self.templates[template.id] = template
        
        self._save_templates()
        logger.info(f"Created {len(defaults)} default templates")
    
    def _save_templates(self):
        """Save templates to file."""
        try:
            data = {tid: t.to_dict() for tid, t in self.templates.items()}
            with open(TEMPLATES_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.debug("Templates saved successfully")
        except Exception as e:
            logger.error(f"Failed to save templates: {e}")
    
    def get_template(self, template_id: str) -> Optional[VideoTemplate]:
        """Get template by ID."""
        template = self.templates.get(template_id)
        if template:
            logger.debug(f"Retrieved template: {template_id}")
        return template
    
    def get_all_templates(self) -> List[VideoTemplate]:
        """Get all templates sorted by use count."""
        templates = list(self.templates.values())
        templates.sort(key=lambda t: t.use_count, reverse=True)
        return templates
    
    def create_template(
        self,
        name: str,
        description_template: str,
        tags: Optional[List[str]] = None,
        category_id: str = "20",
        privacy_status: str = "private",
        is_shorts: bool = False,
        made_for_kids: bool = False,
        license_type: str = "youtube",
        embeddable: bool = True,
        public_stats_viewable: bool = True,
        playlist_id: Optional[str] = None
    ) -> VideoTemplate:
        """Create a new template."""
        # Generate unique ID
        template_id = f"template_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        template = VideoTemplate(
            id=template_id,
            name=name,
            description_template=description_template,
            tags=tags or [],
            category_id=category_id,
            privacy_status=privacy_status,
            is_shorts=is_shorts,
            made_for_kids=made_for_kids,
            license_type=license_type,
            embeddable=embeddable,
            public_stats_viewable=public_stats_viewable,
            playlist_id=playlist_id
        )
        
        self.templates[template_id] = template
        self._save_templates()
        logger.info(f"Created template: {name} ({template_id})")
        return template
    
    def update_template(self, template_id: str, **kwargs) -> Optional[VideoTemplate]:
        """Update an existing template."""
        if template_id not in self.templates:
            logger.warning(f"Template not found: {template_id}")
            return None
        
        template = self.templates[template_id]
        
        for key, value in kwargs.items():
            if hasattr(template, key):
                setattr(template, key, value)
        
        template.updated_at = datetime.now().isoformat()
        self._save_templates()
        logger.info(f"Updated template: {template_id}")
        return template
    
    def delete_template(self, template_id: str) -> bool:
        """Delete a template."""
        if template_id in self.templates:
            del self.templates[template_id]
            self._save_templates()
            logger.info(f"Deleted template: {template_id}")
            return True
        logger.warning(f"Template not found for deletion: {template_id}")
        return False
    
    def use_template(self, template_id: str) -> Optional[VideoTemplate]:
        """Mark template as used and return it."""
        template = self.get_template(template_id)
        if template:
            template.use_count += 1
            self._save_templates()
            logger.debug(f"Template used: {template_id} (count: {template.use_count})")
        return template
    
    def duplicate_template(self, template_id: str, new_name: str) -> Optional[VideoTemplate]:
        """Duplicate an existing template."""
        original = self.get_template(template_id)
        if not original:
            return None
        
        return self.create_template(
            name=new_name,
            description_template=original.description_template,
            tags=original.tags.copy(),
            category_id=original.category_id,
            privacy_status=original.privacy_status,
            is_shorts=original.is_shorts,
            made_for_kids=original.made_for_kids,
            license_type=original.license_type,
            embeddable=original.embeddable,
            public_stats_viewable=original.public_stats_viewable,
            playlist_id=original.playlist_id
        )
    
    def export_template(self, template_id: str, file_path: str) -> bool:
        """Export a template to a JSON file."""
        template = self.get_template(template_id)
        if not template:
            return False
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(template.to_dict(), f, indent=2, ensure_ascii=False)
            logger.info(f"Template exported: {template_id} -> {file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to export template: {e}")
            return False
    
    def import_template(self, file_path: str) -> Optional[VideoTemplate]:
        """Import a template from a JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Generate new ID
            data['id'] = f"imported_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            data['created_at'] = datetime.now().isoformat()
            data['updated_at'] = data['created_at']
            data['use_count'] = 0
            
            template = VideoTemplate.from_dict(data)
            self.templates[template.id] = template
            self._save_templates()
            logger.info(f"Template imported: {template.name} ({template.id})")
            return template
        except Exception as e:
            logger.error(f"Failed to import template: {e}")
            return None


# Global template manager instance
_template_manager: Optional[TemplateManager] = None


def get_template_manager() -> TemplateManager:
    """Get the global template manager instance."""
    global _template_manager
    if _template_manager is None:
        _template_manager = TemplateManager()
    return _template_manager
