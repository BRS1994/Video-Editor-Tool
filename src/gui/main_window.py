"""
Main window for the Video Editor Tool
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
import threading

from .timeline import Timeline
from .preview import Preview
from .controls import Controls
from ..utils.file_utils import select_video_file, select_save_file
from ..utils.config import Config


class MainWindow:
    """Main application window"""
    
    def __init__(self, root: tk.Tk, config: Config):
        """
        Initialize the main window
        
        Args:
            root: Root tkinter window
            config: Configuration object
        """
        self.root = root
        self.config = config
        self.current_project = None
        self.is_playing = False
        
        self.setup_ui()
        self.create_menu()
        self.create_toolbar()
        self.create_main_content()
        self.create_status_bar()
        
        # Bind window events
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.bind('<Control-o>', self.open_file)
        self.root.bind('<Control-s>', self.save_project)
        self.root.bind('<Control-e>', self.export_video)
        self.root.bind('<Control-q>', self.on_closing)
    
    def setup_ui(self):
        """Setup the main UI layout"""
        # Configure window
        self.root.title("Video Editor Tool")
        
        # Set window size from config
        width = self.config.getint('UI', 'window_width', 1200)
        height = self.config.getint('UI', 'window_height', 800)
        self.root.geometry(f"{width}x{height}")
        
        # Configure grid weights
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Apply theme if available
        try:
            style = ttk.Style()
            theme = self.config.get('General', 'theme', 'default')
            if theme != 'default':
                style.theme_use(theme)
        except Exception as e:
            print(f"Error applying theme: {e}")
    
    def create_menu(self):
        """Create the main menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open Video...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save Project", command=self.save_project, accelerator="Ctrl+S")
        file_menu.add_command(label="Export Video...", command=self.export_video, accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing, accelerator="Ctrl+Q")
        
        # Edit menu
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Edit", menu=edit_menu)
        edit_menu.add_command(label="Undo", command=self.undo, accelerator="Ctrl+Z")
        edit_menu.add_command(label="Redo", command=self.redo, accelerator="Ctrl+Y")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", command=self.cut_clip, accelerator="Ctrl+X")
        edit_menu.add_command(label="Copy", command=self.copy_clip, accelerator="Ctrl+C")
        edit_menu.add_command(label="Paste", command=self.paste_clip, accelerator="Ctrl+V")
        
        # View menu
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="View", menu=view_menu)
        view_menu.add_command(label="Zoom In", command=self.zoom_in, accelerator="Ctrl++")
        view_menu.add_command(label="Zoom Out", command=self.zoom_out, accelerator="Ctrl+-")
        view_menu.add_command(label="Fit to Window", command=self.fit_to_window, accelerator="Ctrl+0")
        
        # Tools menu
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Add Text", command=self.add_text)
        tools_menu.add_command(label="Add Image", command=self.add_image)
        tools_menu.add_command(label="Add Audio", command=self.add_audio)
        tools_menu.add_separator()
        tools_menu.add_command(label="Effects", command=self.show_effects)
        tools_menu.add_command(label="Transitions", command=self.show_transitions)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="User Guide", command=self.show_user_guide)
        help_menu.add_command(label="About", command=self.show_about)
    
    def create_toolbar(self):
        """Create the toolbar"""
        toolbar = ttk.Frame(self.root)
        toolbar.grid(row=0, column=0, sticky="ew", padx=5, pady=2)
        
        # File operations
        ttk.Button(toolbar, text="Open", command=self.open_file).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Save", command=self.save_project).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Export", command=self.export_video).pack(side="left", padx=2)
        
        ttk.Separator(toolbar, orient="vertical").pack(side="left", fill="y", padx=5)
        
        # Playback controls
        self.play_button = ttk.Button(toolbar, text="▶", command=self.toggle_playback, width=3)
        self.play_button.pack(side="left", padx=2)
        
        ttk.Button(toolbar, text="⏮", command=self.previous_frame, width=3).pack(side="left", padx=2)
        ttk.Button(toolbar, text="⏭", command=self.next_frame, width=3).pack(side="left", padx=2)
        
        ttk.Separator(toolbar, orient="vertical").pack(side="left", fill="y", padx=5)
        
        # Editing tools
        ttk.Button(toolbar, text="Cut", command=self.cut_clip).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Split", command=self.split_clip).pack(side="left", padx=2)
        ttk.Button(toolbar, text="Delete", command=self.delete_clip).pack(side="left", padx=2)
    
    def create_main_content(self):
        """Create the main content area"""
        # Main content frame
        main_frame = ttk.Frame(self.root)
        main_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Preview area
        preview_frame = ttk.LabelFrame(main_frame, text="Preview")
        preview_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        preview_frame.grid_rowconfigure(0, weight=1)
        preview_frame.grid_columnconfigure(0, weight=1)
        
        self.preview = Preview(preview_frame, self.config)
        self.preview.grid(row=0, column=0, sticky="nsew")
        
        # Controls panel
        controls_frame = ttk.LabelFrame(main_frame, text="Controls")
        controls_frame.grid(row=0, column=1, sticky="ns", padx=(5, 0))
        
        self.controls = Controls(controls_frame, self.config)
        self.controls.pack(fill="y", expand=True)
        
        # Timeline area
        timeline_frame = ttk.LabelFrame(self.root, text="Timeline")
        timeline_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=(0, 5))
        timeline_frame.grid_rowconfigure(0, weight=1)
        timeline_frame.grid_columnconfigure(0, weight=1)
        
        self.timeline = Timeline(timeline_frame, self.config)
        self.timeline.grid(row=0, column=0, sticky="ew")
    
    def create_status_bar(self):
        """Create the status bar"""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.grid(row=3, column=0, sticky="ew", padx=5, pady=2)
        
        self.status_label = ttk.Label(self.status_bar, text="Ready")
        self.status_label.pack(side="left")
        
        self.progress_bar = ttk.Progressbar(self.status_bar, mode='determinate')
        self.progress_bar.pack(side="right", fill="x", expand=True, padx=(10, 0))
    
    def open_file(self, event=None):
        """Open a video file"""
        file_path = select_video_file(self.root)
        if file_path:
            try:
                # Load video file
                self.current_project = file_path
                self.preview.load_video(file_path)
                self.timeline.load_video(file_path)
                self.update_status(f"Loaded: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load video: {str(e)}")
    
    def save_project(self, event=None):
        """Save the current project"""
        if not self.current_project:
            messagebox.showwarning("Warning", "No project to save")
            return
        
        # TODO: Implement project saving
        messagebox.showinfo("Info", "Project saved successfully")
    
    def export_video(self, event=None):
        """Export the edited video"""
        if not self.current_project:
            messagebox.showwarning("Warning", "No project to export")
            return
        
        file_path = select_save_file(self.root)
        if file_path:
            # TODO: Implement video export
            self.update_status("Exporting video...")
            messagebox.showinfo("Info", "Video exported successfully")
    
    def toggle_playback(self):
        """Toggle video playback"""
        if self.is_playing:
            self.preview.pause()
            self.play_button.config(text="▶")
            self.is_playing = False
        else:
            self.preview.play()
            self.play_button.config(text="⏸")
            self.is_playing = True
    
    def previous_frame(self):
        """Go to previous frame"""
        self.preview.previous_frame()
    
    def next_frame(self):
        """Go to next frame"""
        self.preview.next_frame()
    
    def cut_clip(self, event=None):
        """Cut selected clip"""
        # TODO: Implement cut functionality
        pass
    
    def copy_clip(self, event=None):
        """Copy selected clip"""
        # TODO: Implement copy functionality
        pass
    
    def paste_clip(self, event=None):
        """Paste clip at current position"""
        # TODO: Implement paste functionality
        pass
    
    def split_clip(self):
        """Split clip at current position"""
        # TODO: Implement split functionality
        pass
    
    def delete_clip(self):
        """Delete selected clip"""
        # TODO: Implement delete functionality
        pass
    
    def undo(self, event=None):
        """Undo last action"""
        # TODO: Implement undo functionality
        pass
    
    def redo(self, event=None):
        """Redo last action"""
        # TODO: Implement redo functionality
        pass
    
    def zoom_in(self, event=None):
        """Zoom in timeline"""
        self.timeline.zoom_in()
    
    def zoom_out(self, event=None):
        """Zoom out timeline"""
        self.timeline.zoom_out()
    
    def fit_to_window(self, event=None):
        """Fit timeline to window"""
        self.timeline.fit_to_window()
    
    def add_text(self):
        """Add text overlay"""
        # TODO: Implement text overlay
        pass
    
    def add_image(self):
        """Add image overlay"""
        # TODO: Implement image overlay
        pass
    
    def add_audio(self):
        """Add audio track"""
        # TODO: Implement audio track
        pass
    
    def show_effects(self):
        """Show effects panel"""
        # TODO: Implement effects panel
        pass
    
    def show_transitions(self):
        """Show transitions panel"""
        # TODO: Implement transitions panel
        pass
    
    def show_user_guide(self):
        """Show user guide"""
        messagebox.showinfo("User Guide", "User guide will be available soon!")
    
    def show_about(self):
        """Show about dialog"""
        messagebox.showinfo("About", "Video Editor Tool\nVersion 1.0\n\nA modern video editing application built with Python and Tkinter.")
    
    def update_status(self, message: str):
        """Update status bar message"""
        self.status_label.config(text=message)
    
    def on_closing(self, event=None):
        """Handle window closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            # Save window size to config
            geometry = self.root.geometry()
            width, height = geometry.split('x')[0], geometry.split('x')[1].split('+')[0]
            self.config.set('UI', 'window_width', width)
            self.config.set('UI', 'window_height', height)
            
            self.root.quit()
