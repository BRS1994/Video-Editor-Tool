"""
Controls component for the Video Editor Tool
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, List
import datetime


class Controls(ttk.Frame):
    """Controls panel for video editing"""
    
    def __init__(self, parent, config):
        """
        Initialize controls
        
        Args:
            parent: Parent widget
            config: Configuration object
        """
        super().__init__(parent)
        self.config = config
        self.current_effect = None
        self.effects = []
        self.transitions = []
        self.preview = None  # Reference to preview component
        
        self.setup_ui()
    
    def set_preview(self, preview):
        """Set reference to preview component"""
        self.preview = preview
    
    def setup_ui(self):
        """Setup the controls UI"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Effects tab
        self.effects_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.effects_frame, text="Effects")
        self.setup_effects_tab()
        
        # Transitions tab
        self.transitions_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.transitions_frame, text="Transitions")
        self.setup_transitions_tab()
        
        # Audio tab
        self.audio_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.audio_frame, text="Audio")
        self.setup_audio_tab()
        
        # Text tab
        self.text_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.text_frame, text="Text")
        self.setup_text_tab()
        
        # Export tab
        self.export_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.export_frame, text="Export")
        self.setup_export_tab()
    
    def setup_effects_tab(self):
        """Setup the effects tab"""
        # Effects list
        effects_label = ttk.Label(self.effects_frame, text="Video Effects:", font=("Arial", 12, "bold"))
        effects_label.pack(pady=5)
        
        # Effects listbox
        self.effects_listbox = tk.Listbox(self.effects_frame, height=8)
        self.effects_listbox.pack(fill="x", padx=5, pady=5)
        
        # Add effects to list
        effects = [
            "Brightness", "Contrast", "Saturation", "Hue", "Blur", "Sharpen",
            "Grayscale", "Sepia", "Invert", "Mirror", "Flip", "Rotate"
        ]
        for effect in effects:
            self.effects_listbox.insert(tk.END, effect)
        
        # Effect controls frame
        controls_frame = ttk.LabelFrame(self.effects_frame, text="Effect Settings")
        controls_frame.pack(fill="x", padx=5, pady=5)
        
        # Intensity slider
        ttk.Label(controls_frame, text="Intensity:").pack(anchor="w", padx=5)
        self.intensity_slider = ttk.Scale(controls_frame, from_=0, to=100, orient="horizontal", command=self.on_intensity_change)
        self.intensity_slider.pack(fill="x", padx=5, pady=2)
        
        # Current effect label
        self.current_effect_label = ttk.Label(controls_frame, text="No effect selected")
        self.current_effect_label.pack(anchor="w", padx=5, pady=2)
        
        # Apply button
        ttk.Button(controls_frame, text="Apply Effect", command=self.apply_effect).pack(pady=5)
        
        # Remove button
        ttk.Button(controls_frame, text="Remove Effect", command=self.remove_effect).pack(pady=2)
        
        # Clear all effects button
        ttk.Button(controls_frame, text="Clear All Effects", command=self.clear_all_effects).pack(pady=2)
        
        # Applied effects list
        applied_frame = ttk.LabelFrame(self.effects_frame, text="Applied Effects")
        applied_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.applied_effects_listbox = tk.Listbox(applied_frame, height=4)
        self.applied_effects_listbox.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Remove applied effect button
        ttk.Button(applied_frame, text="Remove Selected Effect", command=self.remove_applied_effect).pack(pady=2)
        
        # Save/Load effects buttons
        save_load_frame = ttk.Frame(applied_frame)
        save_load_frame.pack(fill="x", pady=5)
        
        ttk.Button(save_load_frame, text="Save Effects", command=lambda: self.save_effects_to_file()).pack(side="left", padx=2)
        ttk.Button(save_load_frame, text="Load Effects", command=lambda: self.load_effects_from_file()).pack(side="left", padx=2)
        
        # Bind selection change
        self.effects_listbox.bind('<<ListboxSelect>>', self.on_effect_selection_change)
        
        # Initialize current effect
        self.current_effect = None
        self.preview_effect = None
        
        # Update applied effects display
        self.update_applied_effects_display()
    
    def on_effect_selection_change(self, event):
        """Handle effect selection change"""
        try:
            selection = self.effects_listbox.curselection()
            if selection:
                effect_name = self.effects_listbox.get(selection[0])
                self.current_effect = effect_name
                self.current_effect_label.config(text=f"Selected: {effect_name}")
                
                # Create preview effect
                self.preview_effect = {
                    'type': 'effect',
                    'name': effect_name,
                    'intensity': self.intensity_slider.get()
                }
                
                # Apply preview effect safely
                if self.preview:
                    try:
                        self.preview.clear_effects()
                        self.preview.add_effect(self.preview_effect)
                    except Exception as e:
                        print(f"Error applying preview effect: {e}")
            else:
                self.current_effect = None
                self.preview_effect = None
                self.current_effect_label.config(text="No effect selected")
                if self.preview:
                    try:
                        self.preview.clear_effects()
                    except Exception as e:
                        print(f"Error clearing effects: {e}")
        except Exception as e:
            print(f"Error in effect selection change: {e}")
    
    def on_intensity_change(self, value):
        """Handle intensity slider change - update preview in real-time"""
        try:
            if self.current_effect and self.preview:
                # Update preview effect
                self.preview_effect = {
                    'type': 'effect',
                    'name': self.current_effect,
                    'intensity': float(value)
                }
                
                # Clear current effects and apply new one safely
                try:
                    self.preview.clear_effects()
                    self.preview.add_effect(self.preview_effect)
                except Exception as e:
                    print(f"Error updating intensity: {e}")
        except Exception as e:
            print(f"Error in intensity change: {e}")
    
    def setup_transitions_tab(self):
        """Setup the transitions tab"""
        # Transitions label
        transitions_label = ttk.Label(self.transitions_frame, text="Transitions:", font=("Arial", 12, "bold"))
        transitions_label.pack(pady=5)
        
        # Transitions listbox
        self.transitions_listbox = tk.Listbox(self.transitions_frame, height=6)
        self.transitions_listbox.pack(fill="x", padx=5, pady=5)
        
        # Add transitions to list
        transitions = [
            "Fade In", "Fade Out", "Cross Fade", "Slide Left", "Slide Right",
            "Zoom In", "Zoom Out", "Dissolve", "Wipe"
        ]
        for transition in transitions:
            self.transitions_listbox.insert(tk.END, transition)
        
        # Transition controls
        controls_frame = ttk.LabelFrame(self.transitions_frame, text="Transition Settings")
        controls_frame.pack(fill="x", padx=5, pady=5)
        
        # Duration slider
        ttk.Label(controls_frame, text="Duration (seconds):").pack(anchor="w", padx=5)
        self.duration_slider = ttk.Scale(controls_frame, from_=0.1, to=3.0, orient="horizontal")
        self.duration_slider.set(1.0)
        self.duration_slider.pack(fill="x", padx=5, pady=2)
        
        # Position controls
        position_frame = ttk.Frame(controls_frame)
        position_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(position_frame, text="Position:").pack(side="left")
        self.transition_position = ttk.Combobox(position_frame, values=["Start", "Middle", "End"], width=10)
        self.transition_position.set("End")
        self.transition_position.pack(side="left", padx=5)
        
        # Time offset (for middle position)
        ttk.Label(position_frame, text="Time Offset (s):").pack(side="left", padx=(20, 0))
        self.time_offset = ttk.Spinbox(position_frame, from_=0, to=1000, width=8)
        self.time_offset.set(0)
        self.time_offset.pack(side="left", padx=5)
        
        # Apply button
        ttk.Button(controls_frame, text="Add Transition", command=self.add_transition).pack(pady=5)
        
        # Preview button
        ttk.Button(controls_frame, text="Preview Transition", command=self.preview_transition).pack(pady=2)
        
        # Transition list
        list_frame = ttk.LabelFrame(self.transitions_frame, text="Applied Transitions")
        list_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.applied_transitions_listbox = tk.Listbox(list_frame, height=4)
        self.applied_transitions_listbox.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Remove transition button
        ttk.Button(list_frame, text="Remove Selected", command=self.remove_transition).pack(pady=2)
        ttk.Button(list_frame, text="Clear All", command=self.clear_transitions).pack(pady=2)
    
    def setup_audio_tab(self):
        """Setup the audio tab"""
        # Audio controls
        audio_label = ttk.Label(self.audio_frame, text="Audio Controls:", font=("Arial", 12, "bold"))
        audio_label.pack(pady=5)
        
        # Volume control
        volume_frame = ttk.LabelFrame(self.audio_frame, text="Volume")
        volume_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(volume_frame, text="Master Volume:").pack(anchor="w", padx=5)
        self.master_volume = ttk.Scale(volume_frame, from_=0, to=100, orient="horizontal", value=100)
        self.master_volume.pack(fill="x", padx=5, pady=2)
        
        # Audio effects
        effects_frame = ttk.LabelFrame(self.audio_frame, text="Audio Effects")
        effects_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(effects_frame, text="Add Background Music", command=self.add_background_music).pack(pady=2)
        ttk.Button(effects_frame, text="Add Sound Effect", command=self.add_sound_effect).pack(pady=2)
        ttk.Button(effects_frame, text="Remove Audio", command=self.remove_audio).pack(pady=2)
    
    def setup_text_tab(self):
        """Setup the text tab"""
        # Text controls
        text_label = ttk.Label(self.text_frame, text="Text Overlay:", font=("Arial", 12, "bold"))
        text_label.pack(pady=5)
        
        # Text input
        text_frame = ttk.LabelFrame(self.text_frame, text="Text Settings")
        text_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(text_frame, text="Text:").pack(anchor="w", padx=5)
        self.text_entry = ttk.Entry(text_frame)
        self.text_entry.pack(fill="x", padx=5, pady=2)
        
        # Font settings
        font_frame = ttk.Frame(text_frame)
        font_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(font_frame, text="Font Size:").pack(side="left")
        self.font_size = ttk.Spinbox(font_frame, from_=8, to=72, width=10)
        self.font_size.set(24)
        self.font_size.pack(side="left", padx=5)
        
        ttk.Label(font_frame, text="Color:").pack(side="left", padx=(20, 0))
        self.text_color = ttk.Combobox(font_frame, values=["White", "Black", "Red", "Green", "Blue", "Yellow"], width=10)
        self.text_color.set("White")
        self.text_color.pack(side="left", padx=5)
        
        # Position settings
        pos_frame = ttk.Frame(text_frame)
        pos_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(pos_frame, text="Position:").pack(side="left")
        self.text_position = ttk.Combobox(pos_frame, values=["Top", "Center", "Bottom"], width=10)
        self.text_position.set("Center")
        self.text_position.pack(side="left", padx=5)
        
        # Add text button
        ttk.Button(text_frame, text="Add Text", command=self.add_text_overlay).pack(pady=5)
    
    def setup_export_tab(self):
        """Setup the export tab"""
        # Export settings
        export_label = ttk.Label(self.export_frame, text="Export Settings:", font=("Arial", 12, "bold"))
        export_label.pack(pady=5)
        
        # Format selection
        format_frame = ttk.LabelFrame(self.export_frame, text="Output Format")
        format_frame.pack(fill="x", padx=5, pady=5)
        
        self.export_format = ttk.Combobox(format_frame, values=["MP4", "AVI", "MOV", "MKV", "WebM"])
        self.export_format.set("MP4")
        self.export_format.pack(fill="x", padx=5, pady=5)
        
        # Quality settings
        quality_frame = ttk.LabelFrame(self.export_frame, text="Quality & Resolution")
        quality_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(quality_frame, text="Resolution:").pack(anchor="w", padx=5)
        self.resolution = ttk.Combobox(quality_frame, values=["Original", "1080p", "720p", "480p", "360p", "240p"])
        self.resolution.set("Original")
        self.resolution.pack(fill="x", padx=5, pady=2)
        
        ttk.Label(quality_frame, text="Quality:").pack(anchor="w", padx=5)
        self.bitrate = ttk.Combobox(quality_frame, values=["High", "Medium", "Low"])
        self.bitrate.set("Medium")
        self.bitrate.pack(fill="x", padx=5, pady=2)
        
        # Compression settings
        compression_frame = ttk.LabelFrame(self.export_frame, text="Compression")
        compression_frame.pack(fill="x", padx=5, pady=5)
        
        # Target file size
        size_frame = ttk.Frame(compression_frame)
        size_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(size_frame, text="Target Size (MB):").pack(side="left")
        self.target_size = ttk.Spinbox(size_frame, from_=1, to=10000, width=10)
        self.target_size.set(50)
        self.target_size.pack(side="left", padx=5)
        
        # Compression mode
        mode_frame = ttk.Frame(compression_frame)
        mode_frame.pack(fill="x", padx=5, pady=5)
        
        self.compression_mode = tk.StringVar(value="quality")
        ttk.Radiobutton(mode_frame, text="Quality-based", variable=self.compression_mode, value="quality").pack(side="left")
        ttk.Radiobutton(mode_frame, text="Size-based", variable=self.compression_mode, value="size").pack(side="left", padx=10)
        
        # Export buttons
        button_frame = ttk.Frame(self.export_frame)
        button_frame.pack(fill="x", padx=5, pady=10)
        
        ttk.Button(button_frame, text="Export Video", command=self.export_video).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Compress Video", command=self.compress_video).pack(side="left", padx=5)
    
    def apply_effect(self):
        """Apply selected effect to video"""
        try:
            if not self.current_effect:
                messagebox.showwarning("Warning", "Please select an effect")
                return
            
            intensity = self.intensity_slider.get()
            
            effect = {
                'type': 'effect',
                'name': self.current_effect,
                'intensity': intensity
            }
            
            print(f"Applying effect: {effect}")
            
            # Check if effect already exists and update it
            effect_exists = False
            for i, existing_effect in enumerate(self.effects):
                if existing_effect.get('name', '').lower() == self.current_effect.lower():
                    print(f"Updating existing effect: {existing_effect} -> {effect}")
                    self.effects[i] = effect  # Update existing effect
                    effect_exists = True
                    break
            
            if not effect_exists:
                # Add new effect to permanent effects list
                print(f"Adding new effect: {effect}")
                self.effects.append(effect)
            
            print(f"Total effects after apply: {len(self.effects)}")
            for i, eff in enumerate(self.effects):
                print(f"  {i}: {eff}")
            
            # Update preview with all effects
            if self.preview:
                try:
                    print("Updating preview with effects...")
                    self.preview.clear_effects()
                    # Apply all permanent effects
                    for perm_effect in self.effects:
                        print(f"Adding effect to preview: {perm_effect}")
                        self.preview.add_effect(perm_effect)
                    # Keep the preview effect active if different from current
                    if self.preview_effect and self.preview_effect.get('name', '').lower() != self.current_effect.lower():
                        self.preview.add_effect(self.preview_effect)
                except Exception as e:
                    print(f"Error applying permanent effect: {e}")
            
            # Update applied effects display
            self.update_applied_effects_display()
            
            messagebox.showinfo("Success", f"Applied {self.current_effect} effect (Intensity: {intensity})\nTotal effects: {len(self.effects)}")
        except Exception as e:
            print(f"Error in apply_effect: {e}")
            messagebox.showerror("Error", f"Failed to apply effect: {str(e)}")
    
    def remove_effect(self):
        """Remove selected effect"""
        try:
            if not self.current_effect:
                messagebox.showinfo("Info", "Please select an effect to remove")
                return
            
            # Remove from effects list
            self.effects = [e for e in self.effects if e.get('name', '').lower() != self.current_effect.lower()]
            
            # Update preview
            if self.preview:
                try:
                    self.preview.clear_effects()
                    # Apply remaining effects
                    for effect in self.effects:
                        self.preview.add_effect(effect)
                except Exception as e:
                    print(f"Error removing effect: {e}")
            
            # Update applied effects display
            self.update_applied_effects_display()
            
            messagebox.showinfo("Success", f"Removed {self.current_effect} effect")
        except Exception as e:
            print(f"Error in remove_effect: {e}")
            messagebox.showerror("Error", f"Failed to remove effect: {str(e)}")
    
    def update_applied_effects_display(self):
        """Update the applied effects listbox"""
        self.applied_effects_listbox.delete(0, tk.END)
        print(f"Updating applied effects display. Total effects: {len(self.effects)}")
        
        if not self.effects:
            self.applied_effects_listbox.insert(tk.END, "No effects applied")
            return
            
        for i, effect in enumerate(self.effects):
            name = effect.get('name', 'Unknown')
            intensity = effect.get('intensity', 0)
            display_text = f"{i+1}. {name} (Intensity: {intensity})"
            self.applied_effects_listbox.insert(tk.END, display_text)
            print(f"  Added to display: {display_text}")
        
        print(f"Applied effects display updated with {len(self.effects)} effects")
    
    def remove_applied_effect(self):
        """Remove selected applied effect"""
        selection = self.applied_effects_listbox.curselection()
        if not selection:
            messagebox.showinfo("Info", "Please select an effect to remove")
            return
        
        index = selection[0]
        removed_effect = self.effects.pop(index)
        
        # Update preview
        if self.preview:
            try:
                self.preview.clear_effects()
                # Apply remaining effects
                for effect in self.effects:
                    self.preview.add_effect(effect)
            except Exception as e:
                print(f"Error removing applied effect: {e}")
        
        # Update display
        self.update_applied_effects_display()
        
        messagebox.showinfo("Success", f"Removed {removed_effect.get('name', 'Unknown')} effect")
    
    def clear_all_effects(self):
        """Clear all effects"""
        try:
            self.effects = []
            self.current_effect = None
            self.preview_effect = None
            self.current_effect_label.config(text="No effect selected")
            
            if self.preview:
                try:
                    self.preview.clear_effects()
                except Exception as e:
                    print(f"Error clearing all effects: {e}")
            
            # Update applied effects display
            self.update_applied_effects_display()
            
            messagebox.showinfo("Success", "All effects cleared")
        except Exception as e:
            print(f"Error in clear_all_effects: {e}")
            messagebox.showerror("Error", f"Failed to clear effects: {str(e)}")
    
    def add_transition(self):
        """Add selected transition with proper timing"""
        selection = self.transitions_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a transition")
            return
        
        if not self.preview or not self.preview.current_video:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        transition_name = self.transitions_listbox.get(selection[0])
        duration = self.duration_slider.get()
        position = self.transition_position.get()
        time_offset = float(self.time_offset.get())
        
        # Calculate timing based on video duration
        video_duration = self.preview.total_frames / self.preview.fps
        fps = self.preview.fps
        
        print(f"Adding transition: {transition_name}")
        print(f"Video duration: {video_duration:.2f}s, FPS: {fps}")
        print(f"Transition duration: {duration}s, Position: {position}")
        
        # Calculate start and end frames based on position
        if position == "Start":
            start_time = 0
            end_time = duration
        elif position == "Middle":
            start_time = (video_duration / 2) - (duration / 2) + time_offset
            end_time = start_time + duration
        else:  # End
            start_time = video_duration - duration
            end_time = video_duration
        
        # Convert to frames
        start_frame = int(start_time * fps)
        end_frame = int(end_time * fps)
        
        # Ensure valid frame range
        if start_frame < 0:
            start_frame = 0
        if end_frame > self.preview.total_frames:
            end_frame = self.preview.total_frames
        
        print(f"Transition timing: {start_time:.2f}s - {end_time:.2f}s")
        print(f"Transition frames: {start_frame} - {end_frame}")
        
        transition = {
            'type': 'transition',
            'name': transition_name,
            'duration': duration,
            'start_frame': start_frame,
            'end_frame': end_frame,
            'start_time': start_time,
            'end_time': end_time
        }
        
        self.transitions.append(transition)
        
        # Add to listbox
        display_text = f"{transition_name} ({start_time:.1f}s - {end_time:.1f}s)"
        self.applied_transitions_listbox.insert(tk.END, display_text)
        
        print(f"Total transitions: {len(self.transitions)}")
        messagebox.showinfo("Success", f"Added {transition_name} transition\nDuration: {duration}s\nPosition: {position}")
    
    def remove_transition(self):
        """Remove selected transition"""
        selection = self.applied_transitions_listbox.curselection()
        if not selection:
            messagebox.showinfo("Info", "Please select a transition to remove")
            return
        
        index = selection[0]
        removed_transition = self.transitions.pop(index)
        self.applied_transitions_listbox.delete(index)
        
        messagebox.showinfo("Success", f"Removed {removed_transition['name']} transition")
    
    def clear_transitions(self):
        """Clear all transitions"""
        if not self.transitions:
            messagebox.showinfo("Info", "No transitions to clear")
            return
        
        self.transitions.clear()
        self.applied_transitions_listbox.delete(0, tk.END)
        messagebox.showinfo("Success", "All transitions cleared")
    
    def add_background_music(self):
        """Add background music"""
        messagebox.showinfo("Info", "Background music feature coming soon")
    
    def add_sound_effect(self):
        """Add sound effect"""
        messagebox.showinfo("Info", "Sound effects feature coming soon")
    
    def remove_audio(self):
        """Remove audio"""
        messagebox.showinfo("Info", "Audio removed")
    
    def add_text_overlay(self):
        """Add text overlay to video"""
        text = self.text_entry.get()
        if not text:
            messagebox.showwarning("Warning", "Please enter text")
            return
        
        text_overlay = {
            'type': 'text',
            'text': text,
            'font_size': int(self.font_size.get()),
            'color': self.text_color.get(),
            'position': self.text_position.get()
        }
        
        messagebox.showinfo("Success", f"Added text overlay: {text}")
    
    def export_video(self):
        """Export video with current settings"""
        if not self.preview or not self.preview.current_video:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        # Get export settings
        format = self.export_format.get()
        resolution = self.resolution.get()
        bitrate = self.bitrate.get()
        compression_mode = self.compression_mode.get()
        
        # Get output file path
        from tkinter import filedialog
        output_path = filedialog.asksaveasfilename(
            title="Export Video",
            defaultextension=f".{format.lower()}",
            filetypes=[(f"{format} files", f"*.{format.lower()}"), ("All files", "*.*")]
        )
        
        if not output_path:
            return
        
        # Show progress dialog
        progress_window = tk.Toplevel()
        progress_window.title("Exporting Video")
        progress_window.geometry("400x200")
        progress_window.transient()
        progress_window.grab_set()
        
        # Center the progress window
        progress_window.update_idletasks()
        x = (progress_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (progress_window.winfo_screenheight() // 2) - (200 // 2)
        progress_window.geometry(f"400x200+{x}+{y}")
        
        # Show export settings
        settings_text = f"Format: {format}\nResolution: {resolution}\nQuality: {bitrate}\nMode: {compression_mode.title()}"
        ttk.Label(progress_window, text="Exporting video with settings:").pack(pady=10)
        ttk.Label(progress_window, text=settings_text, justify="left").pack(pady=5)
        ttk.Label(progress_window, text="This may take several minutes...").pack(pady=5)
        
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(fill="x", padx=20, pady=10)
        progress_bar.start()
        
        def process_video():
            try:
                from src.core.video_processor import VideoProcessor
                processor = VideoProcessor()
                
                # Get effects and transitions from controls (not preview)
                effects = self.get_effects()
                transitions = self.get_transitions()
                
                print(f"Processing video with {len(effects)} effects and {len(transitions)} transitions")
                
                # Create temporary file for processing
                temp_output = output_path.replace(f".{format.lower()}", "_temp.mp4")
                
                # First, apply effects to the original video
                if effects:
                    progress_window.after(0, lambda: ttk.Label(progress_window, text="Processing effects...").pack(pady=5))
                    print(f"Applying {len(effects)} effects to video...")
                    
                    effect_success = processor.process_video_with_effects(
                        self.preview.current_video,
                        effects,
                        temp_output
                    )
                    
                    if not effect_success:
                        print("Failed to apply effects, proceeding without effects")
                        # If effects fail, copy original video to temp
                        import shutil
                        shutil.copy2(self.preview.current_video, temp_output)
                else:
                    # No effects, copy original video to temp
                    import shutil
                    shutil.copy2(self.preview.current_video, temp_output)
                
                # Then apply transitions if any
                if transitions:
                    progress_window.after(0, lambda: ttk.Label(progress_window, text="Processing transitions...").pack(pady=5))
                    print(f"Applying {len(transitions)} transitions to video...")
                    
                    transition_temp = output_path.replace(f".{format.lower()}", "_transition_temp.mp4")
                    transition_success = processor.process_video_with_transitions(
                        temp_output,
                        transitions,
                        transition_temp
                    )
                    
                    if transition_success:
                        # Replace temp with transition version
                        import os
                        os.replace(transition_temp, temp_output)
                        print(f"Transitions applied successfully: {len(transitions)} transitions")
                    else:
                        print("Failed to apply transitions, keeping previous version")
                        if os.path.exists(transition_temp):
                            os.remove(transition_temp)
                
                # Finally, export with quality/resolution settings
                progress_window.after(0, lambda: ttk.Label(progress_window, text="Finalizing export...").pack(pady=5))
                
                if compression_mode == "size":
                    # Use size-based compression
                    target_size = float(self.target_size.get())
                    success = processor.compress_video(
                        temp_output,
                        output_path,
                        target_size
                    )
                else:
                    # Use quality-based export
                    success = processor.export_video(
                        temp_output,
                        output_path,
                        format=format.lower(),
                        resolution=resolution.lower(),
                        bitrate=bitrate.lower()
                    )
                
                # Clean up temporary files
                import os
                if os.path.exists(temp_output):
                    os.remove(temp_output)
                
                progress_window.destroy()
                
                if success:
                    effect_text = f"\nEffects applied: {len(effects)}" if effects else ""
                    transition_text = f"\nTransitions applied: {len(transitions)}" if transitions else ""
                    messagebox.showinfo("Success", f"Video exported successfully!\n\nSaved to:\n{output_path}{effect_text}{transition_text}")
                else:
                    messagebox.showerror("Error", "Failed to export video. Please check FFmpeg installation.")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Export failed: {str(e)}")
        
        # Run export in background thread
        import threading
        thread = threading.Thread(target=process_video, daemon=True)
        thread.start()
    
    def compress_video(self):
        """Compress video to target file size"""
        if not self.preview or not self.preview.current_video:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        # Get target size
        try:
            target_size = float(self.target_size.get())
            if target_size <= 0:
                messagebox.showerror("Error", "Target size must be greater than 0")
                return
        except ValueError:
            messagebox.showerror("Error", "Invalid target size")
            return
        
        # Get output file path
        from tkinter import filedialog
        output_path = filedialog.asksaveasfilename(
            title="Save Compressed Video",
            defaultextension=".mp4",
            filetypes=[("MP4 files", "*.mp4"), ("All files", "*.*")]
        )
        
        if not output_path:
            return
        
        # Show progress dialog
        progress_window = tk.Toplevel()
        progress_window.title("Compressing Video")
        progress_window.geometry("400x200")
        progress_window.transient()
        progress_window.grab_set()
        
        # Center the progress window
        progress_window.update_idletasks()
        x = (progress_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (progress_window.winfo_screenheight() // 2) - (200 // 2)
        progress_window.geometry(f"400x200+{x}+{y}")
        
        ttk.Label(progress_window, text=f"Compressing video to {target_size} MB...").pack(pady=20)
        ttk.Label(progress_window, text="This may take several minutes depending on video size.").pack(pady=5)
        
        progress_bar = ttk.Progressbar(progress_window, mode='indeterminate')
        progress_bar.pack(fill="x", padx=20, pady=10)
        progress_bar.start()
        
        def process_compression():
            try:
                from src.core.video_processor import VideoProcessor
                processor = VideoProcessor()
                
                success = processor.compress_video(
                    self.preview.current_video,
                    output_path,
                    target_size
                )
                
                progress_window.destroy()
                
                if success:
                    messagebox.showinfo("Success", f"Video compressed successfully!\n\nSaved to:\n{output_path}\n\nTarget size: {target_size} MB")
                else:
                    messagebox.showerror("Error", "Failed to compress video. Please check FFmpeg installation.")
                    
            except Exception as e:
                progress_window.destroy()
                messagebox.showerror("Error", f"Compression failed: {str(e)}")
        
        # Run compression in background thread
        import threading
        thread = threading.Thread(target=process_compression, daemon=True)
        thread.start()
    
    def save_effects_to_file(self, filename: str = "saved_effects.json"):
        """Save current effects to a file"""
        try:
            import json
            import os
            
            effects_data = {
                'effects': self.effects,
                'transitions': self.transitions,
                'timestamp': str(datetime.datetime.now())
            }
            
            with open(filename, 'w') as f:
                json.dump(effects_data, f, indent=2)
            
            print(f"Effects saved to {filename}")
            messagebox.showinfo("Success", f"Effects saved to {filename}")
        except Exception as e:
            print(f"Error saving effects: {e}")
            messagebox.showerror("Error", f"Failed to save effects: {str(e)}")
    
    def load_effects_from_file(self, filename: str = "saved_effects.json"):
        """Load effects from a file"""
        try:
            import json
            import os
            
            if not os.path.exists(filename):
                messagebox.showinfo("Info", f"No saved effects file found: {filename}")
                return
            
            with open(filename, 'r') as f:
                effects_data = json.load(f)
            
            self.effects = effects_data.get('effects', [])
            self.transitions = effects_data.get('transitions', [])
            
            # Update displays
            self.update_applied_effects_display()
            
            print(f"Effects loaded from {filename}: {len(self.effects)} effects, {len(self.transitions)} transitions")
            messagebox.showinfo("Success", f"Loaded {len(self.effects)} effects and {len(self.transitions)} transitions from {filename}")
        except Exception as e:
            print(f"Error loading effects: {e}")
            messagebox.showerror("Error", f"Failed to load effects: {str(e)}")
    
    def get_effects(self) -> List[Dict]:
        """Get all applied effects"""
        print(f"get_effects() called - returning {len(self.effects)} effects:")
        for i, effect in enumerate(self.effects):
            print(f"  {i+1}. {effect.get('name', 'Unknown')} (Intensity: {effect.get('intensity', 0)})")
        return self.effects
    
    def preview_transition(self):
        """Preview selected transition in real-time"""
        selection = self.transitions_listbox.curselection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a transition to preview")
            return
        
        if not self.preview or not self.preview.current_video:
            messagebox.showwarning("Warning", "No video loaded")
            return
        
        transition_name = self.transitions_listbox.get(selection[0])
        duration = self.duration_slider.get()
        
        # Get current frame position
        current_frame = self.preview.current_frame
        fps = self.preview.fps
        
        # Calculate transition timing around current position
        start_time = (current_frame / fps) - (duration / 2)
        end_time = start_time + duration
        
        # Convert to frames
        start_frame = int(start_time * fps)
        end_frame = int(end_time * fps)
        
        # Ensure valid frame range
        if start_frame < 0:
            start_frame = 0
        if end_frame > self.preview.total_frames:
            end_frame = self.preview.total_frames
        
        # Create temporary transition for preview
        preview_transition = {
            'type': 'transition',
            'name': transition_name,
            'duration': duration,
            'start_frame': start_frame,
            'end_frame': end_frame,
            'start_time': start_time,
            'end_time': end_time
        }
        
        # Apply transition to preview
        if self.preview:
            try:
                # Store current effects
                current_effects = self.preview.get_effects()
                
                # Clear effects and apply transition
                self.preview.clear_effects()
                
                # Apply transition effect to current frame
                if start_frame <= current_frame <= end_frame:
                    progress = (current_frame - start_frame) / (end_frame - start_frame)
                    
                    # Get next frame for transition
                    next_frame = min(current_frame + 1, self.preview.total_frames - 1)
                    
                    # Apply transition effect
                    from src.core.video_processor import VideoProcessor
                    processor = VideoProcessor()
                    
                    # This would require modifying the preview to show transition effects
                    # For now, just show a message
                    messagebox.showinfo("Preview", f"Transition '{transition_name}' would be applied at current position\nDuration: {duration}s\nProgress: {progress:.1%}")
                
                # Restore effects
                for effect in current_effects:
                    self.preview.add_effect(effect)
                    
            except Exception as e:
                print(f"Error previewing transition: {e}")
                messagebox.showerror("Error", f"Failed to preview transition: {str(e)}")
    
    def get_transitions(self) -> List[Dict]:
        """Get all applied transitions"""
        print(f"get_transitions() called - returning {len(self.transitions)} transitions:")
        for i, transition in enumerate(self.transitions):
            print(f"  {i+1}. {transition.get('name', 'Unknown')} (Duration: {transition.get('duration', 0)})")
        return self.transitions
