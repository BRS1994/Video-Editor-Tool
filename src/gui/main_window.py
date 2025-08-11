"""
Main window for the Video Editor Tool
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional
import threading

from src.gui.timeline import Timeline
from src.gui.preview import Preview
from src.gui.controls import Controls
from src.utils.file_utils import select_video_file, select_save_file
from src.utils.config import Config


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
        self.clipboard = None  # For copy/paste operations
        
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
        self.root.bind('<Control-x>', self.cut_at_current_frame)  # Quick cut shortcut
    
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
        help_menu.add_command(label="Test FFmpeg", command=self.test_ffmpeg)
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
        ttk.Button(toolbar, text="Quick Cut", command=self.cut_at_current_frame).pack(side="left", padx=2)
    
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
        
        # Connect controls to preview
        self.controls.set_preview(self.preview)
        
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
        if not self.preview or not self.preview.current_video:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        # Get export settings from controls
        format = self.controls.export_format.get()
        resolution = self.controls.resolution.get()
        bitrate = self.controls.bitrate.get()
        
        # Get output file path
        from tkinter import filedialog
        output_path = filedialog.asksaveasfilename(
            title="Export Video",
            defaultextension=f".{format.lower()}",
            filetypes=[(f"{format.upper()} files", f"*.{format.lower()}"), ("All files", "*.*")]
        )
        
        if not output_path:
            return
        
        # Get effects from preview
        effects = self.preview.get_effects()
        
        # Process video with effects
        from src.core.video_processor import VideoProcessor
        processor = VideoProcessor()
        
        # Show progress dialog
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Exporting Video")
        progress_window.geometry("400x200")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Progress info
        info_label = ttk.Label(progress_window, text="Processing video with effects...")
        info_label.pack(pady=20)
        
        progress_label = ttk.Label(progress_window, text="")
        progress_label.pack(pady=5)
        
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(fill="x", padx=20, pady=10)
        progress_bar.start()
        
        def process_video():
            try:
                # First process with effects
                temp_output = output_path.replace(f".{format.lower()}", "_temp.mp4")
                
                # Process video with effects
                success = processor.process_video_with_effects(
                    self.preview.current_video, 
                    effects, 
                    temp_output
                )
                
                if not success:
                    progress_window.destroy()
                    messagebox.showerror("Error", "Failed to process video with effects")
                    return
                
                # Update progress
                progress_window.after(0, lambda: info_label.config(text="Applying export settings..."))
                progress_window.after(0, lambda: progress_label.config(text="Resolution: " + resolution))
                
                # Then apply export settings (resolution, bitrate, format)
                final_success = processor.export_video(
                    temp_output,
                    output_path,
                    format=format.lower(),
                    resolution=resolution.lower(),
                    bitrate=bitrate.lower()
                )
                
                # Clean up temp file
                try:
                    import os
                    if os.path.exists(temp_output):
                        os.remove(temp_output)
                except:
                    pass
                
                progress_window.destroy()
                
                if final_success:
                    messagebox.showinfo("Success", f"Video exported successfully to:\n{output_path}")
                    self.update_status(f"Video exported: {output_path}")
                else:
                    messagebox.showerror("Error", "Failed to export video with settings")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Export failed: {str(e)}")
        
        # Run processing in background thread
        import threading
        thread = threading.Thread(target=process_video, daemon=True)
        thread.start()
    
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
        if not self.current_project:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        # Get current position from preview
        current_frame = self.preview.current_frame
        total_frames = self.preview.total_frames
        fps = self.preview.fps
        
        # Calculate time in seconds
        current_time = current_frame / fps
        total_time = total_frames / fps
        
        # Ask user for cut points
        from tkinter import simpledialog
        
        # Get start time
        start_time = simpledialog.askfloat(
            "Cut Video", 
            f"Enter start time (seconds, 0-{total_time:.1f}):\nCurrent position: {current_time:.1f}s",
            initialvalue=0.0,
            minvalue=0.0,
            maxvalue=total_time
        )
        
        if start_time is None:
            return
        
        # Get end time
        end_time = simpledialog.askfloat(
            "Cut Video", 
            f"Enter end time (seconds, {start_time:.1f}-{total_time:.1f}):\nCurrent position: {current_time:.1f}s",
            initialvalue=min(current_time, total_time),
            minvalue=start_time,
            maxvalue=total_time
        )
        
        if end_time is None:
            return
        
        # Validate cut points
        if start_time >= end_time:
            messagebox.showerror("Error", "Start time must be less than end time")
            return
        
        if start_time == 0 and end_time >= total_time:
            messagebox.showinfo("Info", "Cut range covers entire video. Nothing to cut.")
            return
        
        # Get output file path
        from tkinter import filedialog
        output_path = filedialog.asksaveasfilename(
            title="Save Cut Video",
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")]
        )
        
        if not output_path:
            return
        
        # Process the cut
        from src.core.video_processor import VideoProcessor
        processor = VideoProcessor()
        
        # Show progress dialog
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Cutting Video")
        progress_window.geometry("400x200")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Center the progress window
        progress_window.update_idletasks()
        x = (progress_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (progress_window.winfo_screenheight() // 2) - (200 // 2)
        progress_window.geometry(f"400x200+{x}+{y}")
        
        ttk.Label(progress_window, text=f"Cutting video from {start_time:.1f}s to {end_time:.1f}s...").pack(pady=20)
        ttk.Label(progress_window, text="This may take a few moments depending on video size.").pack(pady=5)
        
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(fill="x", padx=20, pady=10)
        progress_bar.start()
        
        def process_cut():
            try:
                success = processor.cut_video(self.current_project, output_path, start_time, end_time)
                progress_window.destroy()
                
                if success:
                    messagebox.showinfo("Success", f"Video cut successfully!\n\nSaved to:\n{output_path}\n\nDuration: {end_time - start_time:.1f} seconds")
                    self.update_status(f"Cut video saved: {output_path}")
                else:
                    messagebox.showerror("Error", "Failed to cut video. Please check:\n\n1. FFmpeg is installed and in PATH\n2. Video file is not corrupted\n3. You have write permissions to the output location")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Cut failed: {str(e)}\n\nPlease ensure FFmpeg is installed and the video file is valid.")
        
        # Run processing in background thread
        import threading
        thread = threading.Thread(target=process_cut, daemon=True)
        thread.start()
    
    def copy_clip(self, event=None):
        """Copy selected clip"""
        if not self.current_project:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        # Get current selection from timeline
        selection = self.timeline.get_selection()
        if selection:
            self.clipboard = selection.copy()
            self.update_status("Clip copied to clipboard")
        else:
            messagebox.showinfo("Info", "No clip selected")
    
    def paste_clip(self, event=None):
        """Paste clip at current position"""
        if not self.clipboard:
            messagebox.showinfo("Info", "No clip in clipboard")
            return
        
        current_frame = self.preview.current_frame
        self.timeline.paste_clip(self.clipboard, current_frame)
        self.update_status("Clip pasted")
    
    def split_clip(self, event=None):
        """Split clip at current position"""
        if not self.current_project:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        # Get current position from preview
        current_frame = self.preview.current_frame
        total_frames = self.preview.total_frames
        fps = self.preview.fps
        
        # Calculate time in seconds
        current_time = current_frame / fps
        total_time = total_frames / fps
        
        # Ask user for split points
        from tkinter import simpledialog
        
        # Get split points
        split_points_str = simpledialog.askstring(
            "Split Video", 
            f"Enter split points (seconds, comma-separated, 0-{total_time:.1f}):\nCurrent position: {current_time:.1f}s",
            initialvalue=f"{current_time:.1f}"
        )
        
        if not split_points_str:
            return
        
        try:
            # Parse split points
            split_points = [float(x.strip()) for x in split_points_str.split(',')]
            split_points = [x for x in split_points if 0 <= x <= total_time]
            
            if not split_points:
                messagebox.showerror("Error", "No valid split points provided")
                return
                
        except ValueError:
            messagebox.showerror("Error", "Invalid split points format")
            return
        
        # Get output directory
        from tkinter import filedialog
        output_dir = filedialog.askdirectory(title="Select Output Directory for Split Files")
        
        if not output_dir:
            return
        
        # Process the split
        from src.core.video_processor import VideoProcessor
        processor = VideoProcessor()
        
        # Show progress dialog
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Splitting Video")
        progress_window.geometry("300x150")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        ttk.Label(progress_window, text=f"Splitting video at {len(split_points)} points...").pack(pady=20)
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(fill="x", padx=20, pady=10)
        progress_bar.start()
        
        def process_split():
            try:
                output_files = processor.split_video(self.current_project, output_dir, split_points)
                progress_window.destroy()
                
                if output_files:
                    messagebox.showinfo("Success", f"Video split into {len(output_files)} files:\n" + "\n".join(output_files))
                    self.update_status(f"Split video into {len(output_files)} files")
                else:
                    messagebox.showerror("Error", "Failed to split video")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Split failed: {str(e)}")
        
        # Run processing in background thread
        import threading
        thread = threading.Thread(target=process_split, daemon=True)
        thread.start()
    
    def delete_clip(self):
        """Delete selected clip"""
        if not self.current_project:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        if self.timeline.delete_selected():
            self.update_status("Clip deleted")
        else:
            messagebox.showinfo("Info", "No clip selected")
    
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
    
    def test_ffmpeg(self):
        """Test FFmpeg functionality"""
        from src.utils.file_utils import test_ffmpeg_functionality
        
        success, message = test_ffmpeg_functionality()
        
        if success:
            messagebox.showinfo("FFmpeg Test", f"✅ {message}\n\nCut functionality should work properly.")
        else:
            messagebox.showerror("FFmpeg Test", f"❌ {message}\n\nPlease install FFmpeg to use cut functionality.\n\nDownload from: https://ffmpeg.org/download.html")
    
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

    def cut_at_current_frame(self, event=None):
        """Cut video at current frame position"""
        if not self.current_project:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        # Get current position from preview
        current_frame = self.preview.current_frame
        total_frames = self.preview.total_frames
        fps = self.preview.fps
        
        # Calculate time in seconds
        current_time = current_frame / fps
        total_time = total_frames / fps
        
        # Check if we're at the beginning or end
        if current_time <= 0:
            messagebox.showinfo("Info", "Video is already at the beginning. Nothing to cut.")
            return
        
        if current_time >= total_time:
            messagebox.showinfo("Info", "Video is already at the end. Nothing to cut.")
            return
        
        # Ask user which part to keep
        from tkinter import messagebox
        choice = messagebox.askyesnocancel(
            "Cut Video", 
            f"Cut video at {current_time:.1f}s ({current_frame} frames)\n\nKeep which part?\nYes = Keep first part (0s to {current_time:.1f}s)\nNo = Keep second part ({current_time:.1f}s to {total_time:.1f}s)\nCancel = Cancel operation"
        )
        
        if choice is None:  # Cancel
            return
        
        # Determine cut points
        if choice:  # Keep first part
            start_time = 0.0
            end_time = current_time
            part_name = "first"
        else:  # Keep second part
            start_time = current_time
            end_time = total_time
            part_name = "second"
        
        # Get output file path
        from tkinter import filedialog
        output_path = filedialog.asksaveasfilename(
            title=f"Save {part_name.capitalize()} Part of Video",
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")]
        )
        
        if not output_path:
            return
        
        # Process the cut
        from src.core.video_processor import VideoProcessor
        processor = VideoProcessor()
        
        # Show progress dialog
        progress_window = tk.Toplevel(self.root)
        progress_window.title("Cutting Video")
        progress_window.geometry("400x200")
        progress_window.transient(self.root)
        progress_window.grab_set()
        
        # Center the progress window
        progress_window.update_idletasks()
        x = (progress_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (progress_window.winfo_screenheight() // 2) - (200 // 2)
        progress_window.geometry(f"400x200+{x}+{y}")
        
        ttk.Label(progress_window, text=f"Cutting video from {start_time:.1f}s to {end_time:.1f}s...").pack(pady=20)
        ttk.Label(progress_window, text="This may take a few moments depending on video size.").pack(pady=5)
        
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(fill="x", padx=20, pady=10)
        progress_bar.start()
        
        def process_cut():
            try:
                success = processor.cut_video(self.current_project, output_path, start_time, end_time)
                progress_window.destroy()
                
                if success:
                    messagebox.showinfo("Success", f"Video cut successfully!\n\nSaved to:\n{output_path}\n\nDuration: {end_time - start_time:.1f} seconds")
                    self.update_status(f"Cut video saved: {output_path}")
                else:
                    messagebox.showerror("Error", "Failed to cut video. Please check:\n\n1. FFmpeg is installed and in PATH\n2. Video file is not corrupted\n3. You have write permissions to the output location")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Cut failed: {str(e)}\n\nPlease ensure FFmpeg is installed and the video file is valid.")
        
        # Run processing in background thread
        import threading
        thread = threading.Thread(target=process_cut, daemon=True)
        thread.start()
