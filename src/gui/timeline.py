"""
Timeline component for the Video Editor Tool
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, List, Dict
import cv2


class Timeline(ttk.Frame):
    """Timeline component for video editing"""
    
    def __init__(self, parent, config):
        """
        Initialize timeline
        
        Args:
            parent: Parent widget
            config: Configuration object
        """
        super().__init__(parent)
        self.config = config
        self.current_video = None
        self.zoom_level = 1.0
        self.clips = []
        self.operations = []
        self.selected_clip = None
        self.dragging = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the timeline UI"""
        # Timeline canvas
        self.canvas = tk.Canvas(self, bg='black', height=100)
        self.canvas.pack(fill="x", expand=True)
        
        # Bind mouse events
        self.canvas.bind('<Button-1>', self.on_click)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.canvas.bind('<Double-Button-1>', self.on_double_click)
        
        # Scrollbar
        self.scrollbar = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.scrollbar.pack(fill="x")
        self.canvas.configure(xscrollcommand=self.scrollbar.set)
        
        # Timeline controls
        controls_frame = ttk.Frame(self)
        controls_frame.pack(fill="x", pady=2)
        
        ttk.Button(controls_frame, text="Zoom In", command=self.zoom_in).pack(side="left", padx=2)
        ttk.Button(controls_frame, text="Zoom Out", command=self.zoom_out).pack(side="left", padx=2)
        ttk.Button(controls_frame, text="Fit", command=self.fit_to_window).pack(side="left", padx=2)
        
        # Time display
        self.time_label = ttk.Label(controls_frame, text="00:00:00 / 00:00:00")
        self.time_label.pack(side="right", padx=5)
    
    def load_video(self, video_path: str):
        """
        Load video into timeline
        
        Args:
            video_path: Path to video file
        """
        self.current_video = video_path
        self.clips = []
        self.operations = []
        self.selected_clip = None
        
        # Get video info
        cap = cv2.VideoCapture(video_path)
        self.total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.fps = cap.get(cv2.CAP_PROP_FPS)
        self.duration = self.total_frames / self.fps
        cap.release()
        
        # Create initial clip
        self.clips.append({
            'id': 0,
            'start_frame': 0,
            'end_frame': self.total_frames - 1,
            'start_time': 0,
            'end_time': self.duration,
            'source': video_path
        })
        
        self.update_timeline()
    
    def add_operation(self, operation: Dict):
        """Add an editing operation to the timeline"""
        self.operations.append(operation)
        self.update_timeline()
    
    def get_selection(self) -> Optional[Dict]:
        """Get currently selected clip"""
        return self.selected_clip
    
    def paste_clip(self, clip_data: Dict, position: int):
        """Paste a clip at the specified position"""
        # Create new clip from clipboard data
        new_clip = clip_data.copy()
        new_clip['id'] = len(self.clips)
        new_clip['start_frame'] = position
        new_clip['end_frame'] = position + (clip_data['end_frame'] - clip_data['start_frame'])
        
        self.clips.append(new_clip)
        self.update_timeline()
    
    def split_clip(self, frame: int):
        """Split clip at the specified frame"""
        for i, clip in enumerate(self.clips):
            if clip['start_frame'] <= frame <= clip['end_frame']:
                # Create two new clips
                clip1 = clip.copy()
                clip1['id'] = len(self.clips)
                clip1['end_frame'] = frame
                clip1['end_time'] = frame / self.fps
                
                clip2 = clip.copy()
                clip2['id'] = len(self.clips) + 1
                clip2['start_frame'] = frame
                clip2['start_time'] = frame / self.fps
                
                # Replace original clip with split clips
                self.clips[i] = clip1
                self.clips.append(clip2)
                break
        
        self.update_timeline()
    
    def delete_selected(self) -> bool:
        """Delete the selected clip"""
        if self.selected_clip:
            self.clips = [clip for clip in self.clips if clip['id'] != self.selected_clip['id']]
            self.selected_clip = None
            self.update_timeline()
            return True
        return False
    
    def on_click(self, event):
        """Handle mouse click on timeline"""
        x = self.canvas.canvasx(event.x)
        y = event.y
        
        # Find clicked clip
        for clip in self.clips:
            clip_x = self.frame_to_x(clip['start_frame'])
            clip_width = self.frame_to_x(clip['end_frame']) - clip_x
            
            if clip_x <= x <= clip_x + clip_width and 10 <= y <= 80:
                self.selected_clip = clip
                self.dragging = True
                self.update_timeline()
                break
    
    def on_drag(self, event):
        """Handle mouse drag on timeline"""
        if self.dragging and self.selected_clip:
            # Update clip position (simplified - just for demo)
            pass
    
    def on_release(self, event):
        """Handle mouse release on timeline"""
        self.dragging = False
    
    def on_double_click(self, event):
        """Handle double click on timeline"""
        x = self.canvas.canvasx(event.x)
        frame = self.x_to_frame(x)
        # Emit event to seek to this frame
        self.event_generate('<<TimelineSeek>>', data=frame)
    
    def frame_to_x(self, frame: int) -> int:
        """Convert frame number to x coordinate"""
        return int(frame * self.zoom_level * 0.1)
    
    def x_to_frame(self, x: int) -> int:
        """Convert x coordinate to frame number"""
        return int(x / (self.zoom_level * 0.1))
    
    def zoom_in(self):
        """Zoom in timeline"""
        self.zoom_level *= 1.2
        self.update_timeline()
    
    def zoom_out(self):
        """Zoom out timeline"""
        self.zoom_level /= 1.2
        self.update_timeline()
    
    def fit_to_window(self):
        """Fit timeline to window"""
        self.zoom_level = 1.0
        self.update_timeline()
    
    def update_timeline(self):
        """Update timeline display"""
        self.canvas.delete("all")
        
        if not self.current_video:
            self.canvas.create_text(50, 50, text="Timeline: No video loaded", fill="white")
            return
        
        # Draw timeline ruler
        self.draw_ruler()
        
        # Draw clips
        for clip in self.clips:
            self.draw_clip(clip)
        
        # Update time display
        self.update_time_display()
    
    def draw_ruler(self):
        """Draw timeline ruler with time markers"""
        # Draw base line
        self.canvas.create_line(0, 90, self.canvas.winfo_width(), 90, fill="white", width=2)
        
        # Draw time markers
        for i in range(0, self.total_frames, int(self.fps * 5)):  # Every 5 seconds
            x = self.frame_to_x(i)
            minutes = int(i // self.fps // 60)
            seconds = int(i // self.fps % 60)
            time_str = f"{minutes:02d}:{seconds:02d}"
            self.canvas.create_line(x, 85, x, 95, fill="white", width=1)
            self.canvas.create_text(x, 75, text=time_str, fill="white", font=("Arial", 8))
    
    def draw_clip(self, clip: Dict):
        """Draw a clip on the timeline"""
        x = self.frame_to_x(clip['start_frame'])
        width = self.frame_to_x(clip['end_frame']) - x
        y = 10
        height = 70
        
        # Determine color based on selection
        if clip == self.selected_clip:
            color = "yellow"
            outline = "white"
        else:
            color = "blue"
            outline = "gray"
        
        # Draw clip rectangle
        self.canvas.create_rectangle(x, y, x + width, y + height, 
                                   fill=color, outline=outline, width=2)
        
        # Draw clip label
        clip_name = f"Clip {clip['id']}"
        self.canvas.create_text(x + width//2, y + height//2, 
                              text=clip_name, fill="black", font=("Arial", 10, "bold"))
    
    def update_time_display(self):
        """Update the time display label"""
        if self.current_video:
            total_time = self.duration
            current_time = 0  # This would be updated based on preview position
            
            total_minutes = int(total_time // 60)
            total_seconds = int(total_time % 60)
            current_minutes = int(current_time // 60)
            current_seconds = int(current_time % 60)
            
            total_str = f"{total_minutes:02d}:{total_seconds:02d}"
            current_str = f"{current_minutes:02d}:{current_seconds:02d}"
            
            self.time_label.config(text=f"{current_str} / {total_str}")
