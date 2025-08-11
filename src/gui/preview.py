"""
Preview component for the Video Editor Tool
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional
import cv2
from PIL import Image, ImageTk
import threading
import time
from src.core.video_processor import VideoProcessor


class Preview(ttk.Frame):
    """Preview component for video playback"""
    
    def __init__(self, parent, config):
        """
        Initialize preview
        
        Args:
            parent: Parent widget
            config: Configuration object
        """
        super().__init__(parent)
        self.config = config
        self.current_video = None
        self.video_capture = None
        self.is_playing = False
        self.current_frame = 0
        self.total_frames = 0
        self.fps = 30
        self.frame_width = 640
        self.frame_height = 480
        self.effects = []  # List of effects to apply
        self.video_processor = VideoProcessor()
        
        # Thread safety
        self.frame_lock = threading.Lock()
        self.effects_lock = threading.Lock()
        self.update_pending = False
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the preview UI"""
        # Preview canvas
        self.canvas = tk.Canvas(self, bg='black', width=640, height=480)
        self.canvas.pack(fill="both", expand=True)
        
        # Bind resize event
        self.canvas.bind('<Configure>', self.on_canvas_resize)
        
        # Default text
        self.canvas.create_text(
            320, 240, 
            text="No video loaded\n\nClick 'Open' to load a video file", 
            fill="white", 
            font=("Arial", 14),
            justify="center"
        )
        
        # Playback controls
        controls_frame = ttk.Frame(self)
        controls_frame.pack(fill="x", pady=5)
        
        # Time slider
        self.time_slider = ttk.Scale(
            controls_frame, 
            from_=0, 
            to=100, 
            orient="horizontal",
            command=self.on_time_change
        )
        self.time_slider.pack(fill="x", padx=5)
        
        # Control buttons
        button_frame = ttk.Frame(controls_frame)
        button_frame.pack(pady=2)
        
        ttk.Button(button_frame, text="⏮", command=self.previous_frame, width=3).pack(side="left", padx=2)
        self.play_button = ttk.Button(button_frame, text="▶", command=self.toggle_playback, width=3)
        self.play_button.pack(side="left", padx=2)
        ttk.Button(button_frame, text="⏭", command=self.next_frame, width=3).pack(side="left", padx=2)
        
        # Volume control
        volume_frame = ttk.Frame(controls_frame)
        volume_frame.pack(side="right", padx=5)
        
        ttk.Label(volume_frame, text="Volume:").pack(side="left")
        self.volume_slider = ttk.Scale(
            volume_frame, 
            from_=0, 
            to=100, 
            orient="horizontal",
            value=50,
            length=100
        )
        self.volume_slider.pack(side="left", padx=2)
    
    def on_canvas_resize(self, event):
        """Handle canvas resize events"""
        if self.video_capture and self.current_video:
            # Redisplay current frame with new canvas size
            self.safe_display_frame(self.current_frame)
    
    def load_video(self, video_path: str):
        """
        Load video for preview
        
        Args:
            video_path: Path to video file
        """
        try:
            # Close previous video if any
            if self.video_capture:
                self.video_capture.release()
            
            # Open new video
            self.video_capture = cv2.VideoCapture(video_path)
            if not self.video_capture.isOpened():
                raise Exception("Could not open video file")
            
            # Get video properties
            self.total_frames = int(self.video_capture.get(cv2.CAP_PROP_FRAME_COUNT))
            self.fps = self.video_capture.get(cv2.CAP_PROP_FPS)
            self.frame_width = int(self.video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.frame_height = int(self.video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # Update UI
            self.current_video = video_path
            self.current_frame = 0
            self.is_playing = False
            
            # Update time slider
            self.time_slider.configure(to=self.total_frames)
            self.time_slider.set(0)
            
            # Update canvas size to match video aspect ratio
            self.update_canvas_size()
            
            # Display first frame
            self.display_frame(0)
            
        except Exception as e:
            self.canvas.delete("all")
            self.canvas.create_text(
                320, 240, 
                text=f"Error loading video:\n{str(e)}", 
                fill="red", 
                font=("Arial", 12),
                justify="center"
            )
            raise e
    
    def update_canvas_size(self):
        """Update canvas size to fit video properly"""
        # Get current canvas size
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        # If canvas is too small, set default size
        if canvas_width < 100 or canvas_height < 100:
            canvas_width = 640
            canvas_height = 480
        
        # Calculate video display size maintaining aspect ratio
        video_ratio = self.frame_width / self.frame_height
        canvas_ratio = canvas_width / canvas_height
        
        if video_ratio > canvas_ratio:
            # Video is wider than canvas
            display_width = canvas_width
            display_height = int(canvas_width / video_ratio)
        else:
            # Video is taller than canvas
            display_height = canvas_height
            display_width = int(canvas_height * video_ratio)
        
        # Update canvas size
        self.canvas.configure(width=display_width, height=display_height)
    
    def display_frame(self, frame_number: int):
        """Display a specific frame - thread-safe version"""
        if not self.video_capture:
            return
        
        # Use lock to prevent concurrent frame updates
        if not self.frame_lock.acquire(blocking=False):
            # If we can't acquire the lock, schedule an update for later
            self.update_pending = True
            return
        
        try:
            self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ret, frame = self.video_capture.read()
            
            if ret:
                # Apply effects to the frame
                processed_frame = self.apply_effects_to_frame(frame)
                
                # Convert BGR to RGB
                frame_rgb = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
                
                # Get current canvas size
                canvas_width = self.canvas.winfo_width()
                canvas_height = self.canvas.winfo_height()
                
                # Resize frame to fit canvas
                frame_resized = cv2.resize(frame_rgb, (canvas_width, canvas_height))
                
                # Convert to PIL Image
                pil_image = Image.fromarray(frame_resized)
                self.photo = ImageTk.PhotoImage(pil_image)
                
                # Display on canvas
                self.canvas.delete("all")
                self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
                
                self.current_frame = frame_number
                
        except Exception as e:
            print(f"Error displaying frame: {e}")
        finally:
            self.frame_lock.release()
    
    def safe_display_frame(self, frame_number: int):
        """Safely display frame from main thread"""
        try:
            self.after(10, lambda: self.display_frame(frame_number))
        except Exception as e:
            print(f"Error in safe display: {e}")
    
    def apply_effects_to_frame(self, frame):
        """Apply all current effects to a frame"""
        with self.effects_lock:
            if not self.effects:
                return frame
            
            processed_frame = frame.copy()
            for effect in self.effects:
                try:
                    processed_frame = self.video_processor.apply_effect_to_frame(processed_frame, effect)
                except Exception as e:
                    print(f"Error applying effect {effect.get('name', 'unknown')}: {e}")
                    continue
            
            return processed_frame
    
    def add_effect(self, effect: dict):
        """Add an effect to the preview"""
        with self.effects_lock:
            # Check if effect already exists and update it
            effect_name = effect.get('name', '').lower()
            existing_effect = None
            
            for i, existing in enumerate(self.effects):
                if existing.get('name', '').lower() == effect_name:
                    existing_effect = i
                    break
            
            if existing_effect is not None:
                # Update existing effect
                self.effects[existing_effect] = effect
            else:
                # Add new effect
                self.effects.append(effect)
        
        # Redisplay current frame with new effect (safely)
        if self.video_capture:
            self.safe_display_frame(self.current_frame)
    
    def remove_effect(self, effect_name: str):
        """Remove an effect from the preview"""
        with self.effects_lock:
            effect_name_lower = effect_name.lower()
            self.effects = [e for e in self.effects if e.get('name', '').lower() != effect_name_lower]
        
        # Redisplay current frame without the effect (safely)
        if self.video_capture:
            self.safe_display_frame(self.current_frame)
    
    def clear_effects(self):
        """Clear all effects"""
        with self.effects_lock:
            self.effects = []
        
        # Redisplay current frame without effects (safely)
        if self.video_capture:
            self.safe_display_frame(self.current_frame)
    
    def get_effects(self):
        """Get current effects"""
        with self.effects_lock:
            return self.effects.copy()
    
    def play(self):
        """Start video playback"""
        if not self.video_capture or self.is_playing:
            return
        
        self.is_playing = True
        self.play_button.config(text="⏸")
        
        def play_thread():
            while self.is_playing and self.current_frame < self.total_frames - 1:
                try:
                    # Only update if no pending updates
                    if not self.update_pending:
                        self.display_frame(self.current_frame)
                        self.time_slider.set(self.current_frame)
                    
                    time.sleep(1 / self.fps)
                    self.current_frame += 1
                    
                    # Check for pending updates
                    if self.update_pending:
                        self.update_pending = False
                        self.display_frame(self.current_frame)
                        
                except Exception as e:
                    print(f"Playback error: {e}")
                    break
            
            if self.current_frame >= self.total_frames - 1:
                self.is_playing = False
                self.play_button.config(text="▶")
        
        threading.Thread(target=play_thread, daemon=True).start()
    
    def pause(self):
        """Pause video playback"""
        self.is_playing = False
        self.play_button.config(text="▶")
    
    def toggle_playback(self):
        """Toggle video playback"""
        if self.is_playing:
            self.pause()
        else:
            self.play()
    
    def previous_frame(self):
        """Go to previous frame"""
        if self.current_frame > 0:
            self.current_frame -= 1
            self.safe_display_frame(self.current_frame)
            self.time_slider.set(self.current_frame)
    
    def next_frame(self):
        """Go to next frame"""
        if self.current_frame < self.total_frames - 1:
            self.current_frame += 1
            self.safe_display_frame(self.current_frame)
            self.time_slider.set(self.current_frame)
    
    def on_time_change(self, value):
        """Handle time slider change"""
        frame_number = int(float(value))
        if frame_number != self.current_frame:
            self.current_frame = frame_number
            self.safe_display_frame(frame_number)
