"""
YouTube Pro Uploader - Main Application
A professional tool for uploading gaming videos to YouTube.
Features: Upload queue, templates, themes, and advanced settings.
"""

import customtkinter as ctk
import threading
import webbrowser
from tkinter import messagebox
import os
import json
from typing import Optional, Dict, Any, List

from config import (
    APP_NAME, APP_VERSION, VIDEO_CATEGORIES, PRIVACY_OPTIONS,
    LICENSE_OPTIONS, DEFAULT_CATEGORY, SUPPORTED_VIDEO_FORMATS,
    SUPPORTED_THUMBNAIL_FORMATS, COLORS, CONFIG_FILE, CREDENTIALS_DIR,
    load_user_config, save_user_config, create_default_config,
    set_theme, get_available_themes, THEMES
)
from auth_manager import AuthManager
from uploader import VideoUploader, UploadProgress
from upload_queue import UploadQueue, QueueItem, QueueItemStatus
from templates import get_template_manager, VideoTemplate
from logger import get_logger
from ui_components import (
    GradientFrame, StyledButton, StyledEntry, StyledTextbox,
    StyledLabel, StyledOptionMenu, StyledSwitch, StyledCheckbox,
    ProgressCard, FileSelector, TagInput, ChannelCard,
    ToastNotification, ThemeSelector, QueueItemCard, UploadQueuePanel,
    TemplateCard, SchedulePicker, CollapsibleSection, StatCard,
    refresh_colors
)

logger = get_logger()


class YouTubeUploaderApp(ctk.CTk):
    """Main application window with advanced features."""
    
    def __init__(self):
        super().__init__()
        logger.info("Initializing YouTube Pro Uploader")
        
        # Load config first
        create_default_config()
        self.user_config = load_user_config()
        
        # Apply saved theme
        self._apply_theme(self.user_config.get("theme", "dark_gaming"))
        
        # Configure window
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1400x900")
        self.minsize(1200, 800)
        
        # Set appearance mode based on theme
        theme_data = THEMES.get(self.user_config.get("theme", "dark_gaming"), {})
        ctk.set_appearance_mode(theme_data.get("appearance", "dark"))
        ctk.set_default_color_theme("blue")
        
        # Configure colors
        self.configure(fg_color=COLORS["bg_dark"])
        
        # Initialize components
        self.auth_manager = AuthManager()
        self.uploader: Optional[VideoUploader] = None
        self.upload_queue: Optional[UploadQueue] = None
        self.template_manager = get_template_manager()
        self.is_uploading = False
        
        # Current view mode
        self.current_view = "upload"  # upload, queue, templates, settings
        
        # Build UI
        self._create_layout()
        self._create_sidebar()
        self._create_main_content()
        
        # Check authentication status
        self._check_auth_status()
        
        logger.info("Application initialized successfully")
    
    def _apply_theme(self, theme_name: str):
        """Apply a theme and update all colors."""
        set_theme(theme_name)
        refresh_colors()
        logger.debug(f"Theme applied: {theme_name}")
    
    def _save_config(self):
        """Save user configuration."""
        save_user_config(self.user_config)
        logger.debug("Configuration saved")
    
    def _create_layout(self):
        """Create main layout structure."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
    
    def _create_sidebar(self):
        """Create sidebar with navigation and branding."""
        self.sidebar = ctk.CTkFrame(self, fg_color=COLORS["bg_medium"], width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(5, weight=1)
        
        # Logo/Title
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        logo_label = StyledLabel(logo_frame, text="▶️", style="title")
        logo_label.pack(side="left")
        
        title_frame = ctk.CTkFrame(logo_frame, fg_color="transparent")
        title_frame.pack(side="left", padx=10)
        
        StyledLabel(title_frame, text="YouTube", style="heading").pack(anchor="w")
        StyledLabel(title_frame, text="Pro Uploader", style="small").pack(anchor="w")
        
        # Channel card
        self.channel_card = ChannelCard(self.sidebar)
        self.channel_card.grid(row=1, column=0, padx=15, pady=10, sticky="ew")
        
        # Auth button
        self.auth_btn = StyledButton(
            self.sidebar,
            text="🔐 Sign In with Google",
            command=self._toggle_auth,
            style="youtube",
            height=45
        )
        self.auth_btn.grid(row=2, column=0, padx=15, pady=10, sticky="ew")
        
        # Navigation
        nav_frame = ctk.CTkFrame(self.sidebar, fg_color=COLORS["bg_light"], corner_radius=12)
        nav_frame.grid(row=3, column=0, padx=15, pady=10, sticky="ew")
        
        StyledLabel(nav_frame, text="📍 Navigation", style="small").pack(pady=(10, 5))
        
        self.nav_buttons = {}
        nav_items = [
            ("upload", "📤 Upload", self._show_upload_view),
            ("queue", "📋 Queue", self._show_queue_view),
            ("templates", "📑 Templates", self._show_templates_view),
            ("settings", "⚙️ Settings", self._show_settings_view),
        ]
        
        for key, text, command in nav_items:
            btn = StyledButton(
                nav_frame,
                text=text,
                command=command,
                style="secondary" if key != "upload" else "primary",
                height=36
            )
            btn.pack(padx=10, pady=3, fill="x")
            self.nav_buttons[key] = btn
        
        # Spacer
        spacer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        spacer.grid(row=5, column=0, sticky="nsew")
        
        # Statistics
        self.stats_frame = ctk.CTkFrame(self.sidebar, fg_color=COLORS["bg_light"], corner_radius=12)
        self.stats_frame.grid(row=6, column=0, padx=15, pady=10, sticky="ew")
        self.stats_frame.grid_columnconfigure(0, weight=1)
        self.stats_frame.grid_columnconfigure(1, weight=1)
        
        StyledLabel(self.stats_frame, text="📊 Session Stats", style="small").grid(
            row=0, column=0, columnspan=2, pady=(10, 5)
        )
        
        self.uploads_count_label = StyledLabel(self.stats_frame, text="0", style="heading")
        self.uploads_count_label.grid(row=1, column=0, pady=5)
        StyledLabel(self.stats_frame, text="Uploaded", style="tiny").grid(row=2, column=0, pady=(0, 10))
        
        self.queue_count_label = StyledLabel(self.stats_frame, text="0", style="heading")
        self.queue_count_label.grid(row=1, column=1, pady=5)
        StyledLabel(self.stats_frame, text="In Queue", style="tiny").grid(row=2, column=1, pady=(0, 10))
        
        # Help section
        help_frame = ctk.CTkFrame(self.sidebar, fg_color=COLORS["bg_light"], corner_radius=10)
        help_frame.grid(row=7, column=0, padx=15, pady=10, sticky="ew")
        
        StyledLabel(help_frame, text="📚 Need Help?", style="small").pack(pady=(10, 5))
        
        help_btn = StyledButton(
            help_frame,
            text="Setup Guide",
            command=self._show_setup_guide,
            style="secondary",
            height=32
        )
        help_btn.pack(padx=10, pady=(0, 10), fill="x")
        
        # Version
        StyledLabel(
            self.sidebar,
            text=f"Version {APP_VERSION}",
            style="tiny"
        ).grid(row=8, column=0, pady=10)
    
    def _create_main_content(self):
        """Create main content area with tabbed views."""
        # Main container
        self.main_frame = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"], corner_radius=0)
        self.main_frame.grid(row=0, column=1, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Create all views
        self._create_upload_view()
        self._create_queue_view()
        self._create_templates_view()
        self._create_settings_view()
        
        # Show default view
        self._show_upload_view()
    
    def _create_upload_view(self):
        """Create the upload view."""
        self.upload_view = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color=COLORS["bg_dark"],
            corner_radius=0
        )
        self.upload_view.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkFrame(self.upload_view, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 20))
        header.grid_columnconfigure(0, weight=1)
        
        StyledLabel(header, text="📤 Upload Your Video", style="title").grid(row=0, column=0, sticky="w")
        StyledLabel(
            header,
            text="Fill in the details below to upload your gaming content",
            style="small"
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # Template quick select
        template_frame = ctk.CTkFrame(header, fg_color="transparent")
        template_frame.grid(row=0, column=1, rowspan=2, sticky="e")
        
        StyledLabel(template_frame, text="Quick Template:", style="small").pack(side="left", padx=(0, 10))
        
        templates = self.template_manager.get_all_templates()
        template_names = ["None"] + [t.name for t in templates]
        
        self.quick_template_menu = StyledOptionMenu(
            template_frame,
            values=template_names,
            command=self._on_quick_template_select,
            width=200
        )
        self.quick_template_menu.pack(side="left")
        
        # Content grid
        content = ctk.CTkFrame(self.upload_view, fg_color="transparent")
        content.grid(row=1, column=0, sticky="nsew", padx=30)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)
        
        # Left column
        left_col = ctk.CTkFrame(content, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        left_col.grid_columnconfigure(0, weight=1)
        
        # Video file selector
        self.video_selector = FileSelector(
            left_col,
            label="📹 Video File",
            file_types=SUPPORTED_VIDEO_FORMATS,
            on_select=self._on_video_selected
        )
        self.video_selector.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        
        # Thumbnail selector
        self.thumbnail_selector = FileSelector(
            left_col,
            label="🖼️ Thumbnail (Optional)",
            file_types=SUPPORTED_THUMBNAIL_FORMATS
        )
        self.thumbnail_selector.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        
        # Title
        title_frame = ctk.CTkFrame(left_col, fg_color=COLORS["bg_medium"], corner_radius=12)
        title_frame.grid(row=2, column=0, sticky="ew", pady=(0, 15))
        title_frame.grid_columnconfigure(0, weight=1)
        
        StyledLabel(title_frame, text="📝 Title", style="heading").grid(
            row=0, column=0, padx=15, pady=(15, 5), sticky="w"
        )
        
        self.title_entry = StyledEntry(title_frame, placeholder="Enter video title...")
        self.title_entry.grid(row=1, column=0, padx=15, pady=(0, 5), sticky="ew")
        
        self.title_counter = StyledLabel(title_frame, text="0/100", style="tiny")
        self.title_counter.configure(text_color=COLORS["text_secondary"])
        self.title_counter.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="e")
        
        self.title_entry.bind("<KeyRelease>", self._update_title_counter)
        
        # Description
        desc_frame = ctk.CTkFrame(left_col, fg_color=COLORS["bg_medium"], corner_radius=12)
        desc_frame.grid(row=3, column=0, sticky="ew", pady=(0, 15))
        desc_frame.grid_columnconfigure(0, weight=1)
        
        StyledLabel(desc_frame, text="📄 Description", style="heading").grid(
            row=0, column=0, padx=15, pady=(15, 5), sticky="w"
        )
        
        self.desc_text = StyledTextbox(desc_frame, height=150)
        self.desc_text.grid(row=1, column=0, padx=15, pady=(0, 5), sticky="ew")
        
        self.desc_counter = StyledLabel(desc_frame, text="0/5000", style="tiny")
        self.desc_counter.configure(text_color=COLORS["text_secondary"])
        self.desc_counter.grid(row=2, column=0, padx=15, pady=(0, 15), sticky="e")
        
        self.desc_text.bind("<KeyRelease>", self._update_desc_counter)
        
        # Tags
        tags_frame = ctk.CTkFrame(left_col, fg_color=COLORS["bg_medium"], corner_radius=12)
        tags_frame.grid(row=4, column=0, sticky="ew", pady=(0, 15))
        tags_frame.grid_columnconfigure(0, weight=1)
        
        StyledLabel(tags_frame, text="🏷️ Tags", style="heading").grid(
            row=0, column=0, padx=15, pady=(15, 5), sticky="w"
        )
        
        self.tag_input = TagInput(tags_frame)
        self.tag_input.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")
        
        # Right column
        right_col = ctk.CTkFrame(content, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(15, 0))
        right_col.grid_columnconfigure(0, weight=1)
        
        # Upload type
        type_frame = ctk.CTkFrame(right_col, fg_color=COLORS["bg_medium"], corner_radius=12)
        type_frame.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        type_frame.grid_columnconfigure(0, weight=1)
        type_frame.grid_columnconfigure(1, weight=1)
        
        StyledLabel(type_frame, text="📺 Upload Type", style="heading").grid(
            row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="w"
        )
        
        self.upload_type_var = ctk.StringVar(value="video")
        
        self.video_radio = ctk.CTkRadioButton(
            type_frame,
            text="Regular Video",
            variable=self.upload_type_var,
            value="video",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            font=ctk.CTkFont(size=13)
        )
        self.video_radio.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="w")
        
        self.shorts_radio = ctk.CTkRadioButton(
            type_frame,
            text="YouTube Shorts",
            variable=self.upload_type_var,
            value="shorts",
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            font=ctk.CTkFont(size=13)
        )
        self.shorts_radio.grid(row=1, column=1, padx=15, pady=(0, 15), sticky="w")
        
        # Settings
        settings_frame = ctk.CTkFrame(right_col, fg_color=COLORS["bg_medium"], corner_radius=12)
        settings_frame.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        settings_frame.grid_columnconfigure(1, weight=1)
        
        StyledLabel(settings_frame, text="⚙️ Video Settings", style="heading").grid(
            row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="w"
        )
        
        # Category
        StyledLabel(settings_frame, text="Category:", style="small").grid(
            row=1, column=0, padx=15, pady=5, sticky="w"
        )
        
        category_names = list(VIDEO_CATEGORIES.values())
        self.category_menu = StyledOptionMenu(settings_frame, values=category_names)
        self.category_menu.set("Gaming")
        self.category_menu.grid(row=1, column=1, padx=15, pady=5, sticky="ew")
        
        # Privacy
        StyledLabel(settings_frame, text="Privacy:", style="small").grid(
            row=2, column=0, padx=15, pady=5, sticky="w"
        )
        
        self.privacy_menu = StyledOptionMenu(
            settings_frame,
            values=[p.capitalize() for p in PRIVACY_OPTIONS]
        )
        self.privacy_menu.set("Private")
        self.privacy_menu.grid(row=2, column=1, padx=15, pady=5, sticky="ew")
        
        # License
        StyledLabel(settings_frame, text="License:", style="small").grid(
            row=3, column=0, padx=15, pady=5, sticky="w"
        )
        
        license_names = list(LICENSE_OPTIONS.values())
        self.license_menu = StyledOptionMenu(settings_frame, values=license_names)
        self.license_menu.set(license_names[0])
        self.license_menu.grid(row=3, column=1, padx=15, pady=(5, 15), sticky="ew")
        
        # Additional options (collapsible)
        options_section = CollapsibleSection(right_col, title="🎛️ Additional Options", expanded=False)
        options_section.grid(row=2, column=0, sticky="ew", pady=(0, 15))
        
        options_content = options_section.get_content_frame()
        
        self.kids_switch = StyledSwitch(options_content, text="Made for Kids")
        self.kids_switch.pack(anchor="w", pady=5)
        
        self.embeddable_switch = StyledSwitch(options_content, text="Allow Embedding")
        self.embeddable_switch.select()
        self.embeddable_switch.pack(anchor="w", pady=5)
        
        self.stats_switch = StyledSwitch(options_content, text="Show Statistics Publicly")
        self.stats_switch.select()
        self.stats_switch.pack(anchor="w", pady=5)
        
        # Schedule picker
        self.schedule_picker = SchedulePicker(right_col)
        self.schedule_picker.grid(row=3, column=0, sticky="ew", pady=(0, 15))
        
        # Playlist selection
        playlist_frame = ctk.CTkFrame(right_col, fg_color=COLORS["bg_medium"], corner_radius=12)
        playlist_frame.grid(row=4, column=0, sticky="ew", pady=(0, 15))
        playlist_frame.grid_columnconfigure(0, weight=1)
        
        StyledLabel(playlist_frame, text="📋 Add to Playlist (Optional)", style="heading").grid(
            row=0, column=0, padx=15, pady=(15, 5), sticky="w"
        )
        
        self.playlist_menu = StyledOptionMenu(playlist_frame, values=["None"])
        self.playlist_menu.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="ew")
        
        self.refresh_playlists_btn = StyledButton(
            playlist_frame,
            text="🔄 Refresh Playlists",
            command=self._refresh_playlists,
            style="secondary",
            height=32
        )
        self.refresh_playlists_btn.grid(row=2, column=0, padx=15, pady=(0, 15))
        
        # Progress card
        self.progress_card = ProgressCard(right_col)
        self.progress_card.grid(row=5, column=0, sticky="ew", pady=(0, 15))
        
        # Action buttons
        action_frame = ctk.CTkFrame(right_col, fg_color="transparent")
        action_frame.grid(row=6, column=0, sticky="ew", pady=(0, 15))
        action_frame.grid_columnconfigure(0, weight=1)
        action_frame.grid_columnconfigure(1, weight=1)
        
        # Upload button
        self.upload_btn = StyledButton(
            action_frame,
            text="🚀 Upload Now",
            command=self._start_upload,
            style="youtube",
            height=50,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.upload_btn.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        
        # Add to queue button
        self.add_queue_btn = StyledButton(
            action_frame,
            text="📋 Add to Queue",
            command=self._add_to_queue,
            style="secondary",
            height=50,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.add_queue_btn.grid(row=0, column=1, sticky="ew", padx=(5, 0))
        
        # Cancel button (hidden by default)
        self.cancel_btn = StyledButton(
            right_col,
            text="❌ Cancel Upload",
            command=self._cancel_upload,
            style="danger",
            height=40
        )
        self.cancel_btn.grid(row=7, column=0, sticky="ew")
        self.cancel_btn.grid_remove()
        
        # Save as template button
        save_template_btn = StyledButton(
            right_col,
            text="💾 Save as Template",
            command=self._save_as_template,
            style="secondary",
            height=36
        )
        save_template_btn.grid(row=8, column=0, sticky="ew", pady=(10, 0))
        
        # Store playlists data
        self.playlists = {}
    
    def _create_queue_view(self):
        """Create the queue view."""
        self.queue_view = ctk.CTkFrame(self.main_frame, fg_color=COLORS["bg_dark"])
        self.queue_view.grid_columnconfigure(0, weight=1)
        self.queue_view.grid_rowconfigure(1, weight=1)
        
        # Header
        header = ctk.CTkFrame(self.queue_view, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 20))
        header.grid_columnconfigure(0, weight=1)
        
        StyledLabel(header, text="📋 Upload Queue", style="title").grid(row=0, column=0, sticky="w")
        StyledLabel(
            header,
            text="Manage your batch upload queue",
            style="small"
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # Queue controls
        controls = ctk.CTkFrame(header, fg_color="transparent")
        controls.grid(row=0, column=1, rowspan=2, sticky="e")
        
        self.start_queue_btn = StyledButton(
            controls,
            text="▶️ Start Queue",
            command=self._start_queue,
            style="success",
            height=40
        )
        self.start_queue_btn.pack(side="left", padx=5)
        
        self.pause_queue_btn = StyledButton(
            controls,
            text="⏸️ Pause",
            command=self._pause_queue,
            style="secondary",
            height=40
        )
        self.pause_queue_btn.pack(side="left", padx=5)
        
        self.clear_queue_btn = StyledButton(
            controls,
            text="🗑️ Clear Completed",
            command=self._clear_completed_queue,
            style="danger",
            height=40
        )
        self.clear_queue_btn.pack(side="left", padx=5)
        
        # Queue panel
        self.queue_panel = UploadQueuePanel(
            self.queue_view,
            on_item_remove=self._on_queue_item_remove,
            on_item_retry=self._on_queue_item_retry,
            height=500
        )
        self.queue_panel.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 30))
    
    def _create_templates_view(self):
        """Create the templates view."""
        self.templates_view = ctk.CTkScrollableFrame(self.main_frame, fg_color=COLORS["bg_dark"])
        self.templates_view.grid_columnconfigure(0, weight=1)
        self.templates_view.grid_columnconfigure(1, weight=1)
        
        # Header
        header = ctk.CTkFrame(self.templates_view, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=30, pady=(30, 20))
        header.grid_columnconfigure(0, weight=1)
        
        StyledLabel(header, text="📑 Video Templates", style="title").grid(row=0, column=0, sticky="w")
        StyledLabel(
            header,
            text="Save and reuse video settings for recurring content",
            style="small"
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))
        
        # Create new template button
        self.new_template_btn = StyledButton(
            header,
            text="➕ Create Template",
            command=self._create_new_template,
            style="primary",
            height=40
        )
        self.new_template_btn.grid(row=0, column=1, rowspan=2, sticky="e")
        
        # Template cards container
        self.templates_container = ctk.CTkFrame(self.templates_view, fg_color="transparent")
        self.templates_container.grid(row=1, column=0, columnspan=2, sticky="ew", padx=30)
        self.templates_container.grid_columnconfigure(0, weight=1)
        self.templates_container.grid_columnconfigure(1, weight=1)
        
        self._refresh_templates_view()
    
    def _create_settings_view(self):
        """Create the settings view."""
        self.settings_view = ctk.CTkScrollableFrame(self.main_frame, fg_color=COLORS["bg_dark"])
        self.settings_view.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkFrame(self.settings_view, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=30, pady=(30, 20))
        
        StyledLabel(header, text="⚙️ Settings", style="title").pack(anchor="w")
        StyledLabel(
            header,
            text="Customize your YouTube Pro Uploader experience",
            style="small"
        ).pack(anchor="w", pady=(5, 0))
        
        # Theme selection
        theme_section = CollapsibleSection(self.settings_view, title="🎨 Appearance", expanded=True)
        theme_section.grid(row=1, column=0, sticky="ew", padx=30, pady=(0, 15))
        
        theme_content = theme_section.get_content_frame()
        
        StyledLabel(theme_content, text="Theme:", style="small").pack(anchor="w", pady=(0, 5))
        
        themes = get_available_themes()
        theme_names = [name for _, name in themes]
        self._themes_map = {name: key for key, name in themes}
        
        current_theme = self.user_config.get("theme", "dark_gaming")
        current_name = THEMES.get(current_theme, {}).get("name", "Dark Gaming")
        
        self.theme_menu = StyledOptionMenu(
            theme_content,
            values=theme_names,
            command=self._on_theme_change
        )
        self.theme_menu.set(current_name)
        self.theme_menu.pack(anchor="w", fill="x", pady=(0, 10))
        
        # Default settings
        defaults_section = CollapsibleSection(self.settings_view, title="📝 Default Values", expanded=True)
        defaults_section.grid(row=2, column=0, sticky="ew", padx=30, pady=(0, 15))
        
        defaults_content = defaults_section.get_content_frame()
        
        StyledLabel(defaults_content, text="Default Category:", style="small").pack(anchor="w", pady=(0, 5))
        self.default_category_menu = StyledOptionMenu(
            defaults_content,
            values=list(VIDEO_CATEGORIES.values())
        )
        self.default_category_menu.set(VIDEO_CATEGORIES.get(self.user_config.get("default_category", "20"), "Gaming"))
        self.default_category_menu.pack(anchor="w", fill="x", pady=(0, 10))
        
        StyledLabel(defaults_content, text="Default Privacy:", style="small").pack(anchor="w", pady=(0, 5))
        self.default_privacy_menu = StyledOptionMenu(
            defaults_content,
            values=[p.capitalize() for p in PRIVACY_OPTIONS]
        )
        self.default_privacy_menu.set(self.user_config.get("default_privacy", "private").capitalize())
        self.default_privacy_menu.pack(anchor="w", fill="x", pady=(0, 10))
        
        # Behavior settings
        behavior_section = CollapsibleSection(self.settings_view, title="🔧 Behavior", expanded=True)
        behavior_section.grid(row=3, column=0, sticky="ew", padx=30, pady=(0, 15))
        
        behavior_content = behavior_section.get_content_frame()
        
        self.auto_shorts_switch = StyledSwitch(behavior_content, text="Auto-add #Shorts tag for short videos")
        if self.user_config.get("auto_add_shorts_tag", True):
            self.auto_shorts_switch.select()
        self.auto_shorts_switch.pack(anchor="w", pady=5)
        
        self.remember_playlist_switch = StyledSwitch(behavior_content, text="Remember last selected playlist")
        if self.user_config.get("remember_last_playlist", True):
            self.remember_playlist_switch.select()
        self.remember_playlist_switch.pack(anchor="w", pady=5)
        
        # Debug settings
        debug_section = CollapsibleSection(self.settings_view, title="🐛 Debug & Logging", expanded=False)
        debug_section.grid(row=4, column=0, sticky="ew", padx=30, pady=(0, 15))
        
        debug_content = debug_section.get_content_frame()
        
        self.debug_switch = StyledSwitch(debug_content, text="Enable debug mode")
        if self.user_config.get("debug_mode", False):
            self.debug_switch.select()
        self.debug_switch.pack(anchor="w", pady=5)
        
        StyledLabel(debug_content, text="Log Level:", style="small").pack(anchor="w", pady=(10, 5))
        self.log_level_menu = StyledOptionMenu(
            debug_content,
            values=["DEBUG", "INFO", "WARNING", "ERROR"]
        )
        self.log_level_menu.set(self.user_config.get("log_level", "INFO"))
        self.log_level_menu.pack(anchor="w", fill="x", pady=(0, 10))
        
        open_logs_btn = StyledButton(
            debug_content,
            text="📂 Open Logs Folder",
            command=self._open_logs_folder,
            style="secondary",
            height=32
        )
        open_logs_btn.pack(anchor="w", pady=5)
        
        # Save button
        save_btn = StyledButton(
            self.settings_view,
            text="💾 Save Settings",
            command=self._save_settings,
            style="primary",
            height=45
        )
        save_btn.grid(row=5, column=0, padx=30, pady=20, sticky="ew")
    
    # ==========================================================================
    # VIEW SWITCHING
    # ==========================================================================
    
    def _show_upload_view(self):
        """Show the upload view."""
        self._hide_all_views()
        self.upload_view.grid(row=0, column=0, sticky="nsew")
        self._update_nav_buttons("upload")
        self.current_view = "upload"
    
    def _show_queue_view(self):
        """Show the queue view."""
        self._hide_all_views()
        self.queue_view.grid(row=0, column=0, sticky="nsew")
        self._update_nav_buttons("queue")
        self.current_view = "queue"
    
    def _show_templates_view(self):
        """Show the templates view."""
        self._hide_all_views()
        self.templates_view.grid(row=0, column=0, sticky="nsew")
        self._update_nav_buttons("templates")
        self.current_view = "templates"
        self._refresh_templates_view()
    
    def _show_settings_view(self):
        """Show the settings view."""
        self._hide_all_views()
        self.settings_view.grid(row=0, column=0, sticky="nsew")
        self._update_nav_buttons("settings")
        self.current_view = "settings"
    
    def _hide_all_views(self):
        """Hide all views."""
        self.upload_view.grid_forget()
        self.queue_view.grid_forget()
        self.templates_view.grid_forget()
        self.settings_view.grid_forget()
    
    def _update_nav_buttons(self, active: str):
        """Update navigation button styles."""
        for key, btn in self.nav_buttons.items():
            if key == active:
                btn.configure(fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"])
            else:
                btn.configure(fg_color=COLORS["bg_light"], hover_color=COLORS["bg_medium"])
    
    # ==========================================================================
    # AUTHENTICATION
    # ==========================================================================
    
    def _check_auth_status(self):
        """Check and update authentication status."""
        if self.auth_manager.is_authenticated():
            self._on_authenticated()
        else:
            self._on_unauthenticated()
    
    def _toggle_auth(self):
        """Toggle authentication state."""
        if self.auth_manager.is_authenticated():
            if messagebox.askyesno("Confirm Logout", "Are you sure you want to sign out?"):
                self.auth_manager.logout()
                self._on_unauthenticated()
                logger.log_auth_event("User logged out")
        else:
            self._authenticate()
    
    def _authenticate(self):
        """Perform authentication."""
        if not self.auth_manager.is_client_secrets_available():
            self._show_setup_guide()
            return
        
        try:
            self.auth_btn.configure(text="🔄 Authenticating...", state="disabled")
            self.update()
            
            def auth_thread():
                try:
                    success = self.auth_manager.authenticate()
                    self.after(0, lambda: self._on_auth_complete(success))
                except Exception as e:
                    self.after(0, lambda: self._on_auth_error(str(e)))
            
            threading.Thread(target=auth_thread, daemon=True).start()
            
        except Exception as e:
            self._on_auth_error(str(e))
    
    def _on_auth_complete(self, success: bool):
        """Handle authentication completion."""
        if success:
            self._on_authenticated()
        else:
            self._on_unauthenticated()
    
    def _on_auth_error(self, error: str):
        """Handle authentication error."""
        self.auth_btn.configure(text="🔐 Sign In with Google", state="normal")
        messagebox.showerror("Authentication Error", error)
        logger.log_auth_event(f"Auth error: {error}", success=False)
    
    def _on_authenticated(self):
        """Update UI for authenticated state."""
        self.auth_btn.configure(text="🚪 Sign Out", state="normal")
        self.upload_btn.configure(state="normal")
        self.add_queue_btn.configure(state="normal")
        
        try:
            channel_info = self.auth_manager.get_channel_info()
            self.channel_card.update_info(channel_info)
        except Exception as e:
            logger.warning(f"Failed to get channel info: {e}")
        
        self.uploader = VideoUploader(self.auth_manager.get_youtube_service())
        self.upload_queue = UploadQueue(self.uploader)
        self.upload_queue.set_callbacks(
            on_item_update=self._on_queue_item_update,
            on_queue_complete=self._on_queue_complete
        )
        
        self._refresh_playlists()
        logger.log_auth_event("User authenticated successfully")
    
    def _on_unauthenticated(self):
        """Update UI for unauthenticated state."""
        self.auth_btn.configure(text="🔐 Sign In with Google", state="normal")
        self.upload_btn.configure(state="disabled")
        self.add_queue_btn.configure(state="disabled")
        self.channel_card.update_info(None)
        self.uploader = None
        self.upload_queue = None
    
    # ==========================================================================
    # UPLOAD FUNCTIONALITY
    # ==========================================================================
    
    def _on_video_selected(self, file_path: str):
        """Handle video file selection."""
        if not self.title_entry.get():
            filename = os.path.splitext(os.path.basename(file_path))[0]
            self.title_entry.insert(0, filename)
            self._update_title_counter()
        logger.debug(f"Video selected: {file_path}")
    
    def _update_title_counter(self, event=None):
        """Update title character counter."""
        count = len(self.title_entry.get())
        self.title_counter.configure(text=f"{count}/100")
        color = COLORS["error"] if count > 100 else COLORS["text_secondary"]
        self.title_counter.configure(text_color=color)
    
    def _update_desc_counter(self, event=None):
        """Update description character counter."""
        count = len(self.desc_text.get("1.0", "end-1c"))
        self.desc_counter.configure(text=f"{count}/5000")
        color = COLORS["error"] if count > 5000 else COLORS["text_secondary"]
        self.desc_counter.configure(text_color=color)
    
    def _refresh_playlists(self):
        """Refresh playlist list."""
        if not self.uploader:
            return
        
        try:
            playlists = self.uploader.get_playlists()
            self.playlists = {"None": None}
            
            for pl in playlists:
                self.playlists[pl["title"]] = pl["id"]
            
            self.playlist_menu.configure(values=list(self.playlists.keys()))
            self.playlist_menu.set("None")
            logger.debug(f"Loaded {len(playlists)} playlists")
            
        except Exception as e:
            logger.error(f"Failed to load playlists: {e}")
            messagebox.showerror("Error", f"Failed to load playlists: {str(e)}")
    
    def _get_category_id(self) -> str:
        """Get selected category ID."""
        selected = self.category_menu.get()
        for cat_id, cat_name in VIDEO_CATEGORIES.items():
            if cat_name == selected:
                return cat_id
        return DEFAULT_CATEGORY
    
    def _get_license_type(self) -> str:
        """Get selected license type."""
        selected = self.license_menu.get()
        for lic_id, lic_name in LICENSE_OPTIONS.items():
            if lic_name == selected:
                return lic_id
        return "youtube"
    
    def _validate_upload(self) -> bool:
        """Validate upload data."""
        if not self.video_selector.get_file():
            messagebox.showerror("Error", "Please select a video file")
            return False
        
        if not self.title_entry.get().strip():
            messagebox.showerror("Error", "Please enter a title")
            return False
        
        if len(self.title_entry.get()) > 100:
            messagebox.showerror("Error", "Title must be 100 characters or less")
            return False
        
        if len(self.desc_text.get("1.0", "end-1c")) > 5000:
            messagebox.showerror("Error", "Description must be 5000 characters or less")
            return False
        
        return True
    
    def _get_upload_data(self) -> Dict[str, Any]:
        """Collect upload data from form."""
        publish_at = None
        if self.schedule_picker.is_enabled():
            publish_at = self.schedule_picker.get_scheduled_datetime()
        
        return {
            "file_path": self.video_selector.get_file(),
            "title": self.title_entry.get().strip(),
            "description": self.desc_text.get("1.0", "end-1c").strip(),
            "tags": self.tag_input.get_tags(),
            "category_id": self._get_category_id(),
            "privacy_status": self.privacy_menu.get().lower(),
            "is_shorts": self.upload_type_var.get() == "shorts",
            "made_for_kids": self.kids_switch.get(),
            "license_type": self._get_license_type(),
            "embeddable": self.embeddable_switch.get(),
            "public_stats_viewable": self.stats_switch.get(),
            "thumbnail_path": self.thumbnail_selector.get_file(),
            "playlist_id": self.playlists.get(self.playlist_menu.get()),
            "publish_at": publish_at
        }
    
    def _start_upload(self):
        """Start the upload process."""
        if not self.uploader:
            messagebox.showerror("Error", "Please sign in first")
            return
        
        if not self._validate_upload():
            return
        
        self.is_uploading = True
        self.upload_btn.grid_remove()
        self.add_queue_btn.grid_remove()
        self.cancel_btn.grid()
        
        upload_data = self._get_upload_data()
        logger.log_upload_start(upload_data["file_path"], upload_data["title"])
        
        def upload_thread():
            result = self.uploader.upload_video(
                **upload_data,
                progress_callback=lambda p: self.after(0, lambda: self._update_progress(p))
            )
            self.after(0, lambda: self._on_upload_complete(result))
        
        threading.Thread(target=upload_thread, daemon=True).start()
    
    def _update_progress(self, progress: UploadProgress):
        """Update progress display."""
        self.progress_card.update_progress(
            progress.progress,
            progress.status,
            progress.get_speed_str(),
            progress.get_eta_str(),
            progress.get_size_str()
        )
    
    def _on_upload_complete(self, result: UploadProgress):
        """Handle upload completion."""
        self.is_uploading = False
        self.cancel_btn.grid_remove()
        self.upload_btn.grid()
        self.add_queue_btn.grid()
        
        if result.is_complete and result.video_id:
            video_url = f"https://youtube.com/watch?v={result.video_id}"
            
            # Update stats
            current = int(self.uploads_count_label.cget("text"))
            self.uploads_count_label.configure(text=str(current + 1))
            
            logger.log_upload_complete(result.video_id, upload_time=0)
            
            if messagebox.askyesno(
                "Upload Complete!",
                f"Your video has been uploaded successfully!\n\n"
                f"Video ID: {result.video_id}\n\n"
                f"Would you like to open it in your browser?"
            ):
                webbrowser.open(video_url)
            
            self._reset_form()
            
        elif result.error:
            logger.log_upload_error(result.error)
            messagebox.showerror("Upload Failed", result.error)
        
        elif result.is_cancelled:
            logger.warning("Upload cancelled")
            messagebox.showinfo("Cancelled", "Upload was cancelled")
    
    def _cancel_upload(self):
        """Cancel current upload."""
        if self.uploader:
            self.uploader.cancel_upload()
            logger.warning("Upload cancelled by user")
    
    def _reset_form(self):
        """Reset the upload form."""
        self.video_selector.clear()
        self.thumbnail_selector.clear()
        self.title_entry.delete(0, "end")
        self.desc_text.delete("1.0", "end")
        self.tag_input.clear()
        self.progress_card.reset()
        self._update_title_counter()
        self._update_desc_counter()
    
    # ==========================================================================
    # QUEUE FUNCTIONALITY
    # ==========================================================================
    
    def _add_to_queue(self):
        """Add current video to upload queue."""
        if not self.upload_queue:
            messagebox.showerror("Error", "Please sign in first")
            return
        
        if not self._validate_upload():
            return
        
        upload_data = self._get_upload_data()
        
        item = self.upload_queue.add_item(**upload_data)
        self.queue_panel.add_item(item.to_dict())
        
        # Update queue count
        self.queue_count_label.configure(text=str(self.upload_queue.pending_count))
        
        logger.log_queue_event("Item added to queue", 1)
        messagebox.showinfo("Added to Queue", f"'{upload_data['title']}' has been added to the upload queue.")
        self._reset_form()
    
    def _start_queue(self):
        """Start processing the upload queue."""
        if not self.upload_queue:
            return
        
        if self.upload_queue.pending_count == 0:
            messagebox.showinfo("Queue Empty", "There are no videos in the queue to upload.")
            return
        
        self.upload_queue.start()
        self.start_queue_btn.configure(text="⏹️ Stop Queue", command=self._stop_queue)
        logger.log_queue_event("Queue started", self.upload_queue.pending_count)
    
    def _stop_queue(self):
        """Stop processing the upload queue."""
        if self.upload_queue:
            self.upload_queue.stop()
            self.start_queue_btn.configure(text="▶️ Start Queue", command=self._start_queue)
            logger.log_queue_event("Queue stopped", self.upload_queue.pending_count)
    
    def _pause_queue(self):
        """Pause/resume the upload queue."""
        if not self.upload_queue:
            return
        
        if self.upload_queue.is_paused:
            self.upload_queue.resume()
            self.pause_queue_btn.configure(text="⏸️ Pause")
            logger.log_queue_event("Queue resumed", self.upload_queue.pending_count)
        else:
            self.upload_queue.pause()
            self.pause_queue_btn.configure(text="▶️ Resume")
            logger.log_queue_event("Queue paused", self.upload_queue.pending_count)
    
    def _clear_completed_queue(self):
        """Clear completed items from queue."""
        if self.upload_queue:
            self.upload_queue.clear_completed()
            # Refresh queue panel
            self.queue_panel.clear_all()
            for item in self.upload_queue.get_ordered_items():
                self.queue_panel.add_item(item.to_dict())
    
    def _on_queue_item_update(self, item: QueueItem):
        """Handle queue item update."""
        self.queue_panel.update_item(
            item.id,
            item.status.value,
            item.progress,
            item.error
        )
        
        # Update counts
        if self.upload_queue:
            self.queue_count_label.configure(text=str(self.upload_queue.pending_count))
            if item.status == QueueItemStatus.COMPLETED:
                current = int(self.uploads_count_label.cget("text"))
                self.uploads_count_label.configure(text=str(current + 1))
    
    def _on_queue_complete(self):
        """Handle queue completion."""
        self.start_queue_btn.configure(text="▶️ Start Queue", command=self._start_queue)
        logger.log_queue_event("Queue completed", 0)
        messagebox.showinfo("Queue Complete", "All videos in the queue have been processed.")
    
    def _on_queue_item_remove(self, item_id: str):
        """Handle queue item removal."""
        if self.upload_queue:
            self.upload_queue.remove_item(item_id)
            self.queue_panel.remove_item(item_id)
            self.queue_count_label.configure(text=str(self.upload_queue.pending_count))
    
    def _on_queue_item_retry(self, item_id: str):
        """Handle queue item retry."""
        if self.upload_queue:
            self.upload_queue.retry_item(item_id)
    
    # ==========================================================================
    # TEMPLATES FUNCTIONALITY
    # ==========================================================================
    
    def _refresh_templates_view(self):
        """Refresh the templates display."""
        # Clear existing cards
        for widget in self.templates_container.winfo_children():
            widget.destroy()
        
        templates = self.template_manager.get_all_templates()
        
        for i, template in enumerate(templates):
            card = TemplateCard(
                self.templates_container,
                template.to_dict(),
                on_select=self._on_template_select,
                on_edit=self._on_template_edit,
                on_delete=self._on_template_delete
            )
            card.grid(row=i // 2, column=i % 2, sticky="ew", padx=10, pady=10)
        
        # Update quick template menu
        template_names = ["None"] + [t.name for t in templates]
        self.quick_template_menu.configure(values=template_names)
    
    def _on_quick_template_select(self, template_name: str):
        """Handle quick template selection."""
        if template_name == "None":
            return
        
        templates = self.template_manager.get_all_templates()
        for template in templates:
            if template.name == template_name:
                self._apply_template(template)
                self.template_manager.use_template(template.id)
                break
    
    def _on_template_select(self, template_data: Dict[str, Any]):
        """Apply selected template to form."""
        template = VideoTemplate.from_dict(template_data)
        self._apply_template(template)
        self.template_manager.use_template(template.id)
        self._show_upload_view()
    
    def _apply_template(self, template: VideoTemplate):
        """Apply template to upload form."""
        self.desc_text.delete("1.0", "end")
        self.desc_text.insert("1.0", template.description_template)
        self._update_desc_counter()
        
        self.tag_input.set_tags(template.tags)
        
        # Set category
        category_name = VIDEO_CATEGORIES.get(template.category_id, "Gaming")
        self.category_menu.set(category_name)
        
        # Set privacy
        self.privacy_menu.set(template.privacy_status.capitalize())
        
        # Set upload type
        self.upload_type_var.set("shorts" if template.is_shorts else "video")
        
        # Set switches
        if template.made_for_kids:
            self.kids_switch.select()
        else:
            self.kids_switch.deselect()
        
        if template.embeddable:
            self.embeddable_switch.select()
        else:
            self.embeddable_switch.deselect()
        
        if template.public_stats_viewable:
            self.stats_switch.select()
        else:
            self.stats_switch.deselect()
        
        logger.info(f"Applied template: {template.name}")
    
    def _on_template_edit(self, template_data: Dict[str, Any]):
        """Edit a template."""
        # For now, just apply and let user modify
        self._on_template_select(template_data)
        messagebox.showinfo("Edit Template", "Template loaded. Make changes and click 'Save as Template' to update.")
    
    def _on_template_delete(self, template_id: str):
        """Delete a template."""
        if messagebox.askyesno("Delete Template", "Are you sure you want to delete this template?"):
            self.template_manager.delete_template(template_id)
            self._refresh_templates_view()
    
    def _create_new_template(self):
        """Create a new template from current form state."""
        self._show_upload_view()
        messagebox.showinfo("Create Template", "Fill in the form with your desired settings, then click 'Save as Template'.")
    
    def _save_as_template(self):
        """Save current form as a template."""
        # Get template name
        dialog = ctk.CTkInputDialog(
            text="Enter a name for this template:",
            title="Save Template"
        )
        name = dialog.get_input()
        
        if not name:
            return
        
        template = self.template_manager.create_template(
            name=name,
            description_template=self.desc_text.get("1.0", "end-1c"),
            tags=self.tag_input.get_tags(),
            category_id=self._get_category_id(),
            privacy_status=self.privacy_menu.get().lower(),
            is_shorts=self.upload_type_var.get() == "shorts",
            made_for_kids=self.kids_switch.get(),
            license_type=self._get_license_type(),
            embeddable=self.embeddable_switch.get(),
            public_stats_viewable=self.stats_switch.get(),
            playlist_id=self.playlists.get(self.playlist_menu.get())
        )
        
        logger.info(f"Template created: {name}")
        messagebox.showinfo("Template Saved", f"Template '{name}' has been saved successfully!")
        self._refresh_templates_view()
    
    # ==========================================================================
    # SETTINGS FUNCTIONALITY
    # ==========================================================================
    
    def _on_theme_change(self, theme_name: str):
        """Handle theme change."""
        theme_key = self._themes_map.get(theme_name)
        if theme_key:
            self._apply_theme(theme_key)
            self.user_config["theme"] = theme_key
            
            # Update appearance mode
            theme_data = THEMES.get(theme_key, {})
            ctk.set_appearance_mode(theme_data.get("appearance", "dark"))
            
            # Note: Full theme application would require restarting the app
            # or manually updating all widget colors
            messagebox.showinfo("Theme Changed", 
                "Theme will be fully applied on next restart.\n"
                "Some changes may be visible immediately.")
    
    def _save_settings(self):
        """Save all settings."""
        # Get category ID from name
        selected_category = self.default_category_menu.get()
        for cat_id, cat_name in VIDEO_CATEGORIES.items():
            if cat_name == selected_category:
                self.user_config["default_category"] = cat_id
                break
        
        self.user_config["default_privacy"] = self.default_privacy_menu.get().lower()
        self.user_config["auto_add_shorts_tag"] = self.auto_shorts_switch.get()
        self.user_config["remember_last_playlist"] = self.remember_playlist_switch.get()
        self.user_config["debug_mode"] = self.debug_switch.get()
        self.user_config["log_level"] = self.log_level_menu.get()
        
        # Apply log level
        logger.set_level(self.user_config["log_level"])
        
        self._save_config()
        messagebox.showinfo("Settings Saved", "Your settings have been saved successfully!")
    
    def _open_logs_folder(self):
        """Open the logs folder in file explorer."""
        logs_path = os.path.join(os.path.dirname(__file__), "logs")
        os.makedirs(logs_path, exist_ok=True)
        
        if os.name == 'nt':  # Windows
            os.startfile(logs_path)
        else:
            webbrowser.open(f"file://{logs_path}")
    
    # ==========================================================================
    # HELP & GUIDES
    # ==========================================================================
    
    def _show_setup_guide(self):
        """Show setup guide dialog."""
        guide = ctk.CTkToplevel(self)
        guide.title("Setup Guide")
        guide.geometry("600x500")
        guide.transient(self)
        guide.grab_set()
        
        guide.update_idletasks()
        x = (guide.winfo_screenwidth() - 600) // 2
        y = (guide.winfo_screenheight() - 500) // 2
        guide.geometry(f"600x500+{x}+{y}")
        
        guide.configure(fg_color=COLORS["bg_dark"])
        
        content = ctk.CTkScrollableFrame(guide, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=20)
        
        StyledLabel(content, text="🚀 Setup Guide", style="title").pack(anchor="w", pady=(0, 20))
        
        steps = [
            ("1️⃣", "Create a Google Cloud Project",
             "Go to console.cloud.google.com and create a new project."),
            ("2️⃣", "Enable YouTube Data API v3",
             "In your project, go to APIs & Services > Enable APIs and Services.\n"
             "Search for 'YouTube Data API v3' and enable it."),
            ("3️⃣", "Create OAuth 2.0 Credentials",
             "Go to APIs & Services > Credentials.\n"
             "Click 'Create Credentials' > 'OAuth client ID'.\n"
             "Select 'Desktop app' as application type."),
            ("4️⃣", "Download Client Secrets",
             "Download the JSON file (you can keep Google's filename)."),
            ("5️⃣", "Place the File",
             f"Put the JSON file in the 'credentials' folder\nnext to the .exe file:\n{CREDENTIALS_DIR}"),
            ("6️⃣", "Configure OAuth Consent Screen",
             "Add yourself as a test user in the OAuth consent screen settings."),
        ]
        
        for emoji, title, desc in steps:
            frame = ctk.CTkFrame(content, fg_color=COLORS["bg_medium"], corner_radius=10)
            frame.pack(fill="x", pady=5)
            
            header = ctk.CTkFrame(frame, fg_color="transparent")
            header.pack(fill="x", padx=15, pady=(10, 5))
            
            StyledLabel(header, text=f"{emoji} {title}", style="heading").pack(anchor="w")
            StyledLabel(frame, text=desc, style="small").pack(anchor="w", padx=15, pady=(0, 10))
        
        StyledButton(
            content,
            text="🌐 Open Google Cloud Console",
            command=lambda: webbrowser.open("https://console.cloud.google.com/"),
            style="youtube"
        ).pack(pady=20)


def main():
    """Main entry point."""
    logger.info("=" * 60)
    logger.info("Starting YouTube Pro Uploader")
    logger.info("=" * 60)
    
    app = YouTubeUploaderApp()
    app.mainloop()
    
    logger.info("Application closed")


if __name__ == "__main__":
    main()
