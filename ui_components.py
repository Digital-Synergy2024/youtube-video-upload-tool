"""
Custom UI Components
Professional-looking custom widgets for the YouTube Uploader.
"""

import customtkinter as ctk
from PIL import Image, ImageTk
import os
import io
import threading
from typing import Callable, Optional, List, Dict, Any
from datetime import datetime

from config import COLORS, get_theme, get_available_themes
from logger import get_logger

logger = get_logger()


def refresh_colors():
    """Refresh COLORS from config after theme change."""
    global COLORS
    from config import COLORS as NEW_COLORS
    COLORS = NEW_COLORS


class GradientFrame(ctk.CTkFrame):
    """A frame with gradient-like appearance."""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_dark"], **kwargs)


class StyledButton(ctk.CTkButton):
    """Custom styled button with hover effects."""
    
    def __init__(self, master, text, command=None, style="primary", **kwargs):
        colors = {
            "primary": (COLORS["accent"], COLORS["accent_hover"]),
            "secondary": (COLORS["bg_light"], COLORS["bg_medium"]),
            "success": (COLORS["success"], "#00cc6a"),
            "danger": (COLORS["error"], "#ff6666"),
            "youtube": (COLORS["youtube_red"], "#cc0000")
        }
        
        fg_color, hover_color = colors.get(style, colors["primary"])
        
        # Extract font from kwargs if provided, otherwise use default
        font = kwargs.pop('font', ctk.CTkFont(size=14, weight="bold"))
        
        super().__init__(
            master,
            text=text,
            command=command,
            fg_color=fg_color,
            hover_color=hover_color,
            corner_radius=8,
            font=font,
            **kwargs
        )


class StyledEntry(ctk.CTkEntry):
    """Custom styled entry field."""
    
    def __init__(self, master, placeholder="", **kwargs):
        super().__init__(
            master,
            placeholder_text=placeholder,
            fg_color=COLORS["bg_medium"],
            border_color=COLORS["bg_light"],
            text_color=COLORS["text_primary"],
            placeholder_text_color=COLORS["text_secondary"],
            corner_radius=8,
            font=ctk.CTkFont(size=13),
            **kwargs
        )


class StyledTextbox(ctk.CTkTextbox):
    """Custom styled textbox."""
    
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=COLORS["bg_medium"],
            border_color=COLORS["bg_light"],
            text_color=COLORS["text_primary"],
            corner_radius=8,
            font=ctk.CTkFont(size=13),
            **kwargs
        )


class StyledLabel(ctk.CTkLabel):
    """Custom styled label."""
    
    def __init__(self, master, text, style="normal", **kwargs):
        fonts = {
            "title": ctk.CTkFont(size=24, weight="bold"),
            "subtitle": ctk.CTkFont(size=18, weight="bold"),
            "heading": ctk.CTkFont(size=16, weight="bold"),
            "normal": ctk.CTkFont(size=14),
            "small": ctk.CTkFont(size=12),
            "tiny": ctk.CTkFont(size=10)
        }
        
        super().__init__(
            master,
            text=text,
            font=fonts.get(style, fonts["normal"]),
            text_color=COLORS["text_primary"],
            **kwargs
        )


class StyledOptionMenu(ctk.CTkOptionMenu):
    """Custom styled option menu."""
    
    def __init__(self, master, values, **kwargs):
        super().__init__(
            master,
            values=values,
            fg_color=COLORS["bg_medium"],
            button_color=COLORS["bg_light"],
            button_hover_color=COLORS["accent"],
            dropdown_fg_color=COLORS["bg_medium"],
            dropdown_hover_color=COLORS["accent"],
            corner_radius=8,
            font=ctk.CTkFont(size=13),
            **kwargs
        )


class StyledSwitch(ctk.CTkSwitch):
    """Custom styled switch."""
    
    def __init__(self, master, text, **kwargs):
        super().__init__(
            master,
            text=text,
            fg_color=COLORS["bg_light"],
            progress_color=COLORS["accent"],
            button_color=COLORS["text_primary"],
            button_hover_color=COLORS["accent_hover"],
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_primary"],
            **kwargs
        )


class StyledCheckbox(ctk.CTkCheckBox):
    """Custom styled checkbox."""
    
    def __init__(self, master, text, **kwargs):
        super().__init__(
            master,
            text=text,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            border_color=COLORS["bg_light"],
            checkmark_color=COLORS["text_primary"],
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_primary"],
            **kwargs
        )


class ProgressCard(ctk.CTkFrame):
    """Enhanced progress card for upload status with speed and ETA."""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=12, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        
        # Status label
        self.status_label = StyledLabel(self, text="Ready to upload", style="heading")
        self.status_label.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            self,
            fg_color=COLORS["bg_light"],
            progress_color=COLORS["accent"],
            corner_radius=4,
            height=20
        )
        self.progress_bar.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.progress_bar.set(0)
        
        # Info frame for percentage, speed, ETA
        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.info_frame.grid_columnconfigure(1, weight=1)
        
        # Percentage label
        self.percent_label = StyledLabel(self.info_frame, text="0%", style="normal")
        self.percent_label.grid(row=0, column=0, sticky="w")
        
        # Size label
        self.size_label = StyledLabel(self.info_frame, text="", style="small")
        self.size_label.configure(text_color=COLORS["text_secondary"])
        self.size_label.grid(row=0, column=1, sticky="e", padx=10)
        
        # Speed label
        self.speed_label = StyledLabel(self.info_frame, text="", style="small")
        self.speed_label.configure(text_color=COLORS["success"])
        self.speed_label.grid(row=0, column=2, sticky="e", padx=10)
        
        # ETA label
        self.eta_label = StyledLabel(self.info_frame, text="", style="small")
        self.eta_label.configure(text_color=COLORS["text_secondary"])
        self.eta_label.grid(row=0, column=3, sticky="e")
    
    def update_progress(self, progress: float, status: str, speed_str: str = "", 
                        eta_str: str = "", size_str: str = ""):
        """Update progress display with enhanced metrics."""
        self.progress_bar.set(progress / 100)
        self.percent_label.configure(text=f"{progress:.0f}%")
        self.status_label.configure(text=status)
        
        if speed_str:
            self.speed_label.configure(text=f"⚡ {speed_str}")
        if eta_str:
            self.eta_label.configure(text=f"⏱️ {eta_str}")
        if size_str:
            self.size_label.configure(text=f"📦 {size_str}")
    
    def reset(self):
        """Reset progress display."""
        self.progress_bar.set(0)
        self.percent_label.configure(text="0%")
        self.status_label.configure(text="Ready to upload")
        self.speed_label.configure(text="")
        self.eta_label.configure(text="")
        self.size_label.configure(text="")


class FileSelector(ctk.CTkFrame):
    """File selector component with drag-drop visual."""
    
    def __init__(self, master, label: str, file_types: list, on_select: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=12, **kwargs)
        
        self.file_types = file_types
        self.on_select = on_select
        self.file_path = None
        
        self.grid_columnconfigure(0, weight=1)
        
        # Label
        self.label = StyledLabel(self, text=label, style="heading")
        self.label.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")
        
        # Drop zone
        self.drop_zone = ctk.CTkFrame(
            self,
            fg_color=COLORS["bg_dark"],
            corner_radius=8,
            border_width=2,
            border_color=COLORS["bg_light"]
        )
        self.drop_zone.grid(row=1, column=0, padx=15, pady=(5, 15), sticky="ew")
        self.drop_zone.grid_columnconfigure(0, weight=1)
        
        # Icon/Text
        self.icon_label = StyledLabel(
            self.drop_zone,
            text="📁",
            style="title"
        )
        self.icon_label.grid(row=0, column=0, pady=(20, 5))
        
        self.text_label = StyledLabel(
            self.drop_zone,
            text="Click to browse or drag & drop",
            style="small"
        )
        self.text_label.grid(row=1, column=0, pady=(0, 5))
        
        self.file_label = StyledLabel(
            self.drop_zone,
            text="No file selected",
            style="tiny"
        )
        self.file_label.configure(text_color=COLORS["text_secondary"])
        self.file_label.grid(row=2, column=0, pady=(0, 20))
        
        # Browse button
        self.browse_btn = StyledButton(
            self,
            text="Browse",
            command=self._browse,
            style="secondary",
            width=100,
            height=32
        )
        self.browse_btn.grid(row=2, column=0, padx=15, pady=(0, 15))
        
        # Make drop zone clickable
        self.drop_zone.bind("<Button-1>", lambda e: self._browse())
        self.icon_label.bind("<Button-1>", lambda e: self._browse())
        self.text_label.bind("<Button-1>", lambda e: self._browse())
    
    def _browse(self):
        """Open file browser."""
        from tkinter import filedialog
        
        file_path = filedialog.askopenfilename(filetypes=self.file_types)
        if file_path:
            self.set_file(file_path)
    
    def set_file(self, file_path: str):
        """Set selected file."""
        self.file_path = file_path
        filename = os.path.basename(file_path)
        
        # Truncate filename if too long
        if len(filename) > 40:
            filename = filename[:37] + "..."
        
        self.file_label.configure(text=filename, text_color=COLORS["success"])
        self.icon_label.configure(text="✅")
        
        if self.on_select:
            self.on_select(file_path)
    
    def get_file(self) -> Optional[str]:
        """Get selected file path."""
        return self.file_path
    
    def clear(self):
        """Clear selection."""
        self.file_path = None
        self.file_label.configure(text="No file selected", text_color=COLORS["text_secondary"])
        self.icon_label.configure(text="📁")


class TagInput(ctk.CTkFrame):
    """Tag input component with visual tags."""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.tags = []
        self.grid_columnconfigure(0, weight=1)
        
        # Entry frame
        entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        entry_frame.grid(row=0, column=0, sticky="ew")
        entry_frame.grid_columnconfigure(0, weight=1)
        
        self.entry = StyledEntry(entry_frame, placeholder="Add tag and press Enter")
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.entry.bind("<Return>", self._add_tag)
        
        self.add_btn = StyledButton(
            entry_frame,
            text="+",
            command=self._add_tag,
            style="secondary",
            width=40,
            height=32
        )
        self.add_btn.grid(row=0, column=1)
        
        # Tags display frame
        self.tags_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.tags_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
    
    def _add_tag(self, event=None):
        """Add a tag."""
        tag = self.entry.get().strip()
        if tag and tag not in self.tags:
            self.tags.append(tag)
            self._render_tags()
        self.entry.delete(0, "end")
    
    def _remove_tag(self, tag: str):
        """Remove a tag."""
        if tag in self.tags:
            self.tags.remove(tag)
            self._render_tags()
    
    def _render_tags(self):
        """Render all tags."""
        # Clear existing
        for widget in self.tags_frame.winfo_children():
            widget.destroy()
        
        # Create tag widgets
        for i, tag in enumerate(self.tags):
            tag_frame = ctk.CTkFrame(
                self.tags_frame,
                fg_color=COLORS["accent"],
                corner_radius=15
            )
            tag_frame.grid(row=i // 5, column=i % 5, padx=2, pady=2)
            
            tag_label = ctk.CTkLabel(
                tag_frame,
                text=f"  {tag}  ✕",
                font=ctk.CTkFont(size=11),
                text_color="white",
                cursor="hand2"
            )
            tag_label.pack(padx=5, pady=3)
            tag_label.bind("<Button-1>", lambda e, t=tag: self._remove_tag(t))
    
    def get_tags(self) -> list:
        """Get all tags."""
        return self.tags.copy()
    
    def set_tags(self, tags: list):
        """Set tags."""
        self.tags = tags.copy()
        self._render_tags()
    
    def clear(self):
        """Clear all tags."""
        self.tags = []
        self._render_tags()


class ChannelCard(ctk.CTkFrame):
    """Channel info display card."""
    
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=12, **kwargs)
        
        self.grid_columnconfigure(1, weight=1)
        
        # Avatar placeholder
        self.avatar_frame = ctk.CTkFrame(
            self,
            width=60,
            height=60,
            corner_radius=30,
            fg_color=COLORS["accent"]
        )
        self.avatar_frame.grid(row=0, column=0, rowspan=2, padx=15, pady=15)
        self.avatar_frame.grid_propagate(False)
        
        self.avatar_label = ctk.CTkLabel(
            self.avatar_frame,
            text="👤",
            font=ctk.CTkFont(size=24)
        )
        self.avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Channel name
        self.name_label = StyledLabel(self, text="Not connected", style="heading")
        self.name_label.grid(row=0, column=1, sticky="sw", pady=(15, 0))
        
        # Stats
        self.stats_label = StyledLabel(self, text="Sign in to view channel", style="small")
        self.stats_label.configure(text_color=COLORS["text_secondary"])
        self.stats_label.grid(row=1, column=1, sticky="nw", pady=(0, 15))
    
    def update_info(self, channel_info: dict):
        """Update channel information."""
        if channel_info:
            self.name_label.configure(text=channel_info["title"])
            
            subs = int(channel_info.get("subscriber_count", 0))
            videos = int(channel_info.get("video_count", 0))
            
            # Format subscriber count
            if subs >= 1000000:
                subs_str = f"{subs / 1000000:.1f}M"
            elif subs >= 1000:
                subs_str = f"{subs / 1000:.1f}K"
            else:
                subs_str = str(subs)
            
            self.stats_label.configure(text=f"{subs_str} subscribers • {videos} videos")
            
            # Try to load avatar
            self._load_avatar(channel_info.get("thumbnail", ""))
        else:
            self.name_label.configure(text="Not connected")
            self.stats_label.configure(text="Sign in to view channel")
            self.avatar_label.configure(text="👤")
    
    def _load_avatar(self, url: str):
        """Load avatar image from URL in background."""
        if not url:
            return
        
        def load():
            try:
                import requests
                response = requests.get(url, timeout=10)
                if response.status_code == 200:
                    image = Image.open(io.BytesIO(response.content))
                    image = image.resize((50, 50), Image.Resampling.LANCZOS)
                    
                    # Create circular mask
                    mask = Image.new('L', (50, 50), 0)
                    from PIL import ImageDraw
                    draw = ImageDraw.Draw(mask)
                    draw.ellipse((0, 0, 50, 50), fill=255)
                    
                    # Apply mask
                    output = Image.new('RGBA', (50, 50), (0, 0, 0, 0))
                    output.paste(image, mask=mask)
                    
                    # Update UI in main thread
                    self.after(0, lambda: self._set_avatar_image(output))
            except Exception as e:
                logger.debug(f"Failed to load avatar: {e}")
        
        threading.Thread(target=load, daemon=True).start()
    
    def _set_avatar_image(self, image: Image.Image):
        """Set avatar image (must be called from main thread)."""
        try:
            ctk_image = ctk.CTkImage(light_image=image, dark_image=image, size=(50, 50))
            self.avatar_label.configure(image=ctk_image, text="")
            self._avatar_image = ctk_image  # Keep reference
        except Exception as e:
            logger.debug(f"Failed to set avatar: {e}")


# =============================================================================
# ADVANCED UI COMPONENTS
# =============================================================================

class ToastNotification(ctk.CTkFrame):
    """Toast notification popup."""
    
    def __init__(self, master, message: str, toast_type: str = "info", 
                 duration: int = 3000, **kwargs):
        super().__init__(master, corner_radius=12, **kwargs)
        
        colors = {
            "info": COLORS["accent"],
            "success": COLORS["success"],
            "warning": COLORS["warning"],
            "error": COLORS["error"]
        }
        
        icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌"
        }
        
        self.configure(fg_color=colors.get(toast_type, COLORS["bg_medium"]))
        
        # Content frame
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Icon
        icon_label = ctk.CTkLabel(
            content,
            text=icons.get(toast_type, "ℹ️"),
            font=ctk.CTkFont(size=16)
        )
        icon_label.pack(side="left", padx=(0, 10))
        
        # Message
        msg_label = ctk.CTkLabel(
            content,
            text=message,
            font=ctk.CTkFont(size=13),
            text_color="white"
        )
        msg_label.pack(side="left", fill="x", expand=True)
        
        # Close button
        close_btn = ctk.CTkButton(
            content,
            text="✕",
            width=24,
            height=24,
            corner_radius=12,
            fg_color="transparent",
            hover_color="rgba(255,255,255,0.2)",
            command=self.destroy
        )
        close_btn.pack(side="right", padx=(10, 0))
        
        # Auto-dismiss
        if duration > 0:
            self.after(duration, self.destroy)


class ThemeSelector(ctk.CTkFrame):
    """Theme selection component."""
    
    def __init__(self, master, on_theme_change: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=12, **kwargs)
        
        self.on_theme_change = on_theme_change
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        header = StyledLabel(self, text="🎨 Theme", style="heading")
        header.grid(row=0, column=0, padx=15, pady=(15, 10), sticky="w")
        
        # Theme dropdown
        themes = get_available_themes()
        theme_names = [name for _, name in themes]
        
        self.theme_var = ctk.StringVar(value=theme_names[0] if theme_names else "Dark Gaming")
        self.theme_menu = StyledOptionMenu(
            self,
            values=theme_names,
            command=self._on_theme_selected,
            variable=self.theme_var
        )
        self.theme_menu.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")
        
        self._themes_map = {name: key for key, name in themes}
    
    def _on_theme_selected(self, theme_name: str):
        """Handle theme selection."""
        theme_key = self._themes_map.get(theme_name)
        if theme_key and self.on_theme_change:
            self.on_theme_change(theme_key)
    
    def set_theme(self, theme_key: str):
        """Set current theme."""
        themes = get_available_themes()
        for key, name in themes:
            if key == theme_key:
                self.theme_var.set(name)
                break


class QueueItemCard(ctk.CTkFrame):
    """Card displaying a queue item."""
    
    def __init__(self, master, item_data: Dict[str, Any], 
                 on_remove: Callable = None, on_retry: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=10, **kwargs)
        
        self.item_data = item_data
        self.on_remove = on_remove
        self.on_retry = on_retry
        
        self.grid_columnconfigure(1, weight=1)
        
        # Status indicator
        status = item_data.get("status", "pending")
        status_colors = {
            "pending": COLORS["text_secondary"],
            "uploading": COLORS["accent"],
            "completed": COLORS["success"],
            "failed": COLORS["error"],
            "cancelled": COLORS["warning"]
        }
        status_icons = {
            "pending": "⏳",
            "uploading": "📤",
            "completed": "✅",
            "failed": "❌",
            "cancelled": "🚫"
        }
        
        self.status_frame = ctk.CTkFrame(
            self,
            width=40,
            height=40,
            corner_radius=20,
            fg_color=status_colors.get(status, COLORS["bg_light"])
        )
        self.status_frame.grid(row=0, column=0, rowspan=2, padx=10, pady=10)
        self.status_frame.grid_propagate(False)
        
        self.status_icon = ctk.CTkLabel(
            self.status_frame,
            text=status_icons.get(status, "⏳"),
            font=ctk.CTkFont(size=16)
        )
        self.status_icon.place(relx=0.5, rely=0.5, anchor="center")
        
        # Title
        title = item_data.get("title", "Untitled")
        if len(title) > 50:
            title = title[:47] + "..."
        
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        self.title_label.grid(row=0, column=1, sticky="sw", padx=5, pady=(10, 0))
        
        # Progress/Status text
        progress = item_data.get("progress", 0)
        if status == "uploading":
            status_text = f"Uploading... {progress:.0f}%"
        elif status == "completed":
            status_text = f"✓ Uploaded - {item_data.get('video_id', '')}"
        elif status == "failed":
            status_text = f"Failed: {item_data.get('error', 'Unknown error')[:50]}"
        else:
            status_text = status.capitalize()
        
        self.status_label = ctk.CTkLabel(
            self,
            text=status_text,
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_secondary"],
            anchor="w"
        )
        self.status_label.grid(row=1, column=1, sticky="nw", padx=5, pady=(0, 10))
        
        # Action buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=0, column=2, rowspan=2, padx=10, pady=10)
        
        if status == "failed" and on_retry:
            retry_btn = ctk.CTkButton(
                btn_frame,
                text="↻",
                width=30,
                height=30,
                corner_radius=15,
                fg_color=COLORS["warning"],
                command=lambda: on_retry(item_data.get("id"))
            )
            retry_btn.pack(side="left", padx=2)
        
        if status in ["pending", "failed", "cancelled"] and on_remove:
            remove_btn = ctk.CTkButton(
                btn_frame,
                text="✕",
                width=30,
                height=30,
                corner_radius=15,
                fg_color=COLORS["error"],
                hover_color="#ff6666",
                command=lambda: on_remove(item_data.get("id"))
            )
            remove_btn.pack(side="left", padx=2)
    
    def update_status(self, status: str, progress: float = 0, error: str = None):
        """Update card status."""
        status_colors = {
            "pending": COLORS["text_secondary"],
            "uploading": COLORS["accent"],
            "completed": COLORS["success"],
            "failed": COLORS["error"],
            "cancelled": COLORS["warning"]
        }
        status_icons = {
            "pending": "⏳",
            "uploading": "📤",
            "completed": "✅",
            "failed": "❌",
            "cancelled": "🚫"
        }
        
        self.status_frame.configure(fg_color=status_colors.get(status, COLORS["bg_light"]))
        self.status_icon.configure(text=status_icons.get(status, "⏳"))
        
        if status == "uploading":
            self.status_label.configure(text=f"Uploading... {progress:.0f}%")
        elif status == "failed" and error:
            self.status_label.configure(text=f"Failed: {error[:50]}")
        else:
            self.status_label.configure(text=status.capitalize())


class UploadQueuePanel(ctk.CTkScrollableFrame):
    """Panel displaying upload queue."""
    
    def __init__(self, master, on_item_remove: Callable = None, 
                 on_item_retry: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_dark"], corner_radius=12, **kwargs)
        
        self.on_item_remove = on_item_remove
        self.on_item_retry = on_item_retry
        self.item_cards: Dict[str, QueueItemCard] = {}
        
        self.grid_columnconfigure(0, weight=1)
        
        # Empty state label
        self.empty_label = StyledLabel(
            self,
            text="📋 No videos in queue\nAdd videos to start batch upload",
            style="small"
        )
        self.empty_label.configure(text_color=COLORS["text_secondary"])
        self.empty_label.grid(row=0, column=0, pady=40)
    
    def add_item(self, item_data: Dict[str, Any]):
        """Add item to queue display."""
        self.empty_label.grid_forget()
        
        card = QueueItemCard(
            self,
            item_data,
            on_remove=self.on_item_remove,
            on_retry=self.on_item_retry
        )
        card.grid(row=len(self.item_cards), column=0, sticky="ew", pady=5, padx=5)
        
        self.item_cards[item_data.get("id", "")] = card
    
    def update_item(self, item_id: str, status: str, progress: float = 0, error: str = None):
        """Update item status."""
        if item_id in self.item_cards:
            self.item_cards[item_id].update_status(status, progress, error)
    
    def remove_item(self, item_id: str):
        """Remove item from display."""
        if item_id in self.item_cards:
            self.item_cards[item_id].destroy()
            del self.item_cards[item_id]
        
        if not self.item_cards:
            self.empty_label.grid(row=0, column=0, pady=40)
    
    def clear_all(self):
        """Clear all items."""
        for card in self.item_cards.values():
            card.destroy()
        self.item_cards.clear()
        self.empty_label.grid(row=0, column=0, pady=40)


class TemplateCard(ctk.CTkFrame):
    """Card for displaying a video template."""
    
    def __init__(self, master, template_data: Dict[str, Any],
                 on_select: Callable = None, on_edit: Callable = None,
                 on_delete: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=10, **kwargs)
        
        self.template_data = template_data
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))
        header_frame.grid_columnconfigure(0, weight=1)
        
        name = template_data.get("name", "Untitled Template")
        self.name_label = ctk.CTkLabel(
            header_frame,
            text=name,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text_primary"],
            anchor="w"
        )
        self.name_label.grid(row=0, column=0, sticky="w")
        
        # Use count badge
        use_count = template_data.get("use_count", 0)
        if use_count > 0:
            badge = ctk.CTkLabel(
                header_frame,
                text=f"Used {use_count}x",
                font=ctk.CTkFont(size=10),
                text_color=COLORS["text_secondary"],
                fg_color=COLORS["bg_light"],
                corner_radius=8
            )
            badge.grid(row=0, column=1, padx=(10, 0))
        
        # Tags preview
        tags = template_data.get("tags", [])[:3]
        if tags:
            tags_text = " • ".join([f"#{t}" for t in tags])
            tags_label = ctk.CTkLabel(
                self,
                text=tags_text,
                font=ctk.CTkFont(size=11),
                text_color=COLORS["text_secondary"],
                anchor="w"
            )
            tags_label.grid(row=1, column=0, sticky="w", padx=15, pady=5)
        
        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="ew", padx=15, pady=(5, 15))
        
        if on_select:
            use_btn = StyledButton(
                btn_frame,
                text="Use Template",
                style="primary",
                width=120,
                height=32,
                command=lambda: on_select(template_data)
            )
            use_btn.pack(side="left", padx=(0, 5))
        
        if on_edit:
            edit_btn = StyledButton(
                btn_frame,
                text="✏️",
                style="secondary",
                width=32,
                height=32,
                command=lambda: on_edit(template_data)
            )
            edit_btn.pack(side="left", padx=2)
        
        if on_delete:
            delete_btn = StyledButton(
                btn_frame,
                text="🗑️",
                style="danger",
                width=32,
                height=32,
                command=lambda: on_delete(template_data.get("id"))
            )
            delete_btn.pack(side="left", padx=2)


class SchedulePicker(ctk.CTkFrame):
    """Date/time picker for scheduled publishing."""
    
    def __init__(self, master, on_change: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=12, **kwargs)
        
        self.on_change = on_change
        self.scheduled_datetime = None
        
        self.grid_columnconfigure(1, weight=1)
        
        # Enable checkbox
        self.enabled_var = ctk.BooleanVar(value=False)
        self.enable_check = StyledCheckbox(
            self,
            text="Schedule for later",
            variable=self.enabled_var,
            command=self._on_toggle
        )
        self.enable_check.grid(row=0, column=0, columnspan=3, padx=15, pady=(15, 10), sticky="w")
        
        # Date entry
        self.date_label = StyledLabel(self, text="Date:", style="small")
        self.date_label.grid(row=1, column=0, padx=(15, 5), pady=5, sticky="w")
        
        self.date_entry = StyledEntry(self, placeholder="YYYY-MM-DD", width=120)
        self.date_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        # Time entry
        self.time_label = StyledLabel(self, text="Time:", style="small")
        self.time_label.grid(row=2, column=0, padx=(15, 5), pady=(5, 15), sticky="w")
        
        self.time_entry = StyledEntry(self, placeholder="HH:MM", width=80)
        self.time_entry.grid(row=2, column=1, padx=5, pady=(5, 15), sticky="w")
        
        # Initially disable inputs
        self._set_inputs_state("disabled")
    
    def _on_toggle(self):
        """Handle enable/disable toggle."""
        if self.enabled_var.get():
            self._set_inputs_state("normal")
            # Set default to tomorrow
            tomorrow = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
            from datetime import timedelta
            tomorrow += timedelta(days=1)
            self.date_entry.delete(0, "end")
            self.date_entry.insert(0, tomorrow.strftime("%Y-%m-%d"))
            self.time_entry.delete(0, "end")
            self.time_entry.insert(0, "12:00")
        else:
            self._set_inputs_state("disabled")
    
    def _set_inputs_state(self, state: str):
        """Enable/disable input fields."""
        self.date_entry.configure(state=state)
        self.time_entry.configure(state=state)
    
    def get_scheduled_datetime(self) -> Optional[str]:
        """Get scheduled datetime as ISO 8601 string."""
        if not self.enabled_var.get():
            return None
        
        try:
            date_str = self.date_entry.get()
            time_str = self.time_entry.get()
            dt = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            return dt.isoformat() + "Z"
        except ValueError:
            return None
    
    def is_enabled(self) -> bool:
        """Check if scheduling is enabled."""
        return self.enabled_var.get()


class CollapsibleSection(ctk.CTkFrame):
    """Collapsible settings section."""
    
    def __init__(self, master, title: str, expanded: bool = True, **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=12, **kwargs)
        
        self.expanded = expanded
        self.grid_columnconfigure(0, weight=1)
        
        # Header (clickable)
        self.header = ctk.CTkFrame(self, fg_color="transparent", cursor="hand2")
        self.header.grid(row=0, column=0, sticky="ew", padx=15, pady=10)
        self.header.grid_columnconfigure(0, weight=1)
        
        self.arrow_label = ctk.CTkLabel(
            self.header,
            text="▼" if expanded else "▶",
            font=ctk.CTkFont(size=12),
            width=20
        )
        self.arrow_label.grid(row=0, column=0, sticky="w")
        
        self.title_label = ctk.CTkLabel(
            self.header,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text_primary"]
        )
        self.title_label.grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # Content frame
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        if expanded:
            self.content.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 15))
        
        # Bind click events
        self.header.bind("<Button-1>", self._toggle)
        self.arrow_label.bind("<Button-1>", self._toggle)
        self.title_label.bind("<Button-1>", self._toggle)
    
    def _toggle(self, event=None):
        """Toggle expanded state."""
        self.expanded = not self.expanded
        
        if self.expanded:
            self.content.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 15))
            self.arrow_label.configure(text="▼")
        else:
            self.content.grid_forget()
            self.arrow_label.configure(text="▶")
    
    def get_content_frame(self) -> ctk.CTkFrame:
        """Get the content frame to add widgets to."""
        return self.content


class StatCard(ctk.CTkFrame):
    """Statistics display card."""
    
    def __init__(self, master, title: str, value: str, icon: str = "📊", **kwargs):
        super().__init__(master, fg_color=COLORS["bg_medium"], corner_radius=12, **kwargs)
        
        self.grid_columnconfigure(0, weight=1)
        
        # Icon
        icon_label = ctk.CTkLabel(
            self,
            text=icon,
            font=ctk.CTkFont(size=24)
        )
        icon_label.grid(row=0, column=0, pady=(15, 5))
        
        # Value
        self.value_label = ctk.CTkLabel(
            self,
            text=value,
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["accent"]
        )
        self.value_label.grid(row=1, column=0, pady=5)
        
        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=ctk.CTkFont(size=11),
            text_color=COLORS["text_secondary"]
        )
        self.title_label.grid(row=2, column=0, pady=(0, 15))
    
    def update_value(self, value: str):
        """Update displayed value."""
        self.value_label.configure(text=value)
