"""
Video processing module for the Video Editor Tool
"""

import cv2
import numpy as np
import subprocess
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import tempfile


class VideoProcessor:
    """Video processing class for applying effects and edits"""
    
    def __init__(self):
        """Initialize video processor"""
        self.temp_dir = None
        self.current_video = None
        self.video_info = None
    
    def load_video(self, video_path: str) -> bool:
        """
        Load video file and get its properties
        
        Args:
            video_path: Path to video file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return False
            
            # Get video properties
            self.video_info = {
                'path': video_path,
                'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                'fps': cap.get(cv2.CAP_PROP_FPS),
                'frame_count': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
                'duration': int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) / cap.get(cv2.CAP_PROP_FPS),
                'codec': int(cap.get(cv2.CAP_PROP_FOURCC))
            }
            
            cap.release()
            self.current_video = video_path
            return True
            
        except Exception as e:
            print(f"Error loading video: {e}")
            return False
    
    def get_video_info(self, video_path: str) -> Optional[Dict]:
        """
        Get detailed video information
        
        Args:
            video_path: Path to video file
            
        Returns:
            Dict: Video information or None if error
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return None
            
            # Get video properties
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            
            cap.release()
            
            # Get file size
            file_size = os.path.getsize(video_path)
            file_size_mb = file_size / (1024 * 1024)
            
            return {
                'path': video_path,
                'width': width,
                'height': height,
                'fps': fps,
                'frame_count': frame_count,
                'duration': duration,
                'file_size_mb': file_size_mb,
                'resolution': f"{width}x{height}",
                'aspect_ratio': f"{width/height:.2f}:1" if height > 0 else "unknown"
            }
            
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None
    
    def apply_effect_to_frame(self, frame: np.ndarray, effect: Dict) -> np.ndarray:
        """
        Apply effect to a single frame
        
        Args:
            frame: Input frame as numpy array
            effect: Effect dictionary with name and parameters
            
        Returns:
            np.ndarray: Processed frame
        """
        try:
            effect_name = effect.get('name', '').lower()
            intensity = effect.get('intensity', 50) / 100.0  # Normalize to 0-1
            
            if effect_name == 'brightness':
                return self._adjust_brightness(frame, intensity)
            elif effect_name == 'contrast':
                return self._adjust_contrast(frame, intensity)
            elif effect_name == 'saturation':
                return self._adjust_saturation(frame, intensity)
            elif effect_name == 'hue':
                return self._adjust_hue(frame, intensity)
            elif effect_name == 'blur':
                return self._apply_blur(frame, intensity)
            elif effect_name == 'sharpen':
                return self._apply_sharpen(frame, intensity)
            elif effect_name == 'grayscale':
                return self._apply_grayscale(frame)
            elif effect_name == 'sepia':
                return self._apply_sepia(frame)
            elif effect_name == 'invert':
                return self._apply_invert(frame)
            elif effect_name == 'mirror':
                return self._apply_mirror(frame)
            elif effect_name == 'flip':
                return self._apply_flip(frame)
            elif effect_name == 'rotate':
                return self._apply_rotate(frame, intensity)
            else:
                return frame
        except Exception as e:
            print(f"Error applying effect {effect.get('name', 'unknown')}: {e}")
            return frame
    
    def _adjust_brightness(self, frame: np.ndarray, intensity: float) -> np.ndarray:
        """Adjust brightness of frame"""
        # Convert intensity from 0-1 to -100 to 100
        brightness_value = (intensity - 0.5) * 200
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] + brightness_value, 0, 255)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    
    def _adjust_contrast(self, frame: np.ndarray, intensity: float) -> np.ndarray:
        """Adjust contrast of frame"""
        # Convert intensity from 0-1 to 0.5 to 2.0
        contrast_value = 0.5 + intensity * 1.5
        return np.clip(frame * contrast_value, 0, 255).astype(np.uint8)
    
    def _adjust_saturation(self, frame: np.ndarray, intensity: float) -> np.ndarray:
        """Adjust saturation of frame"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        # Convert intensity from 0-1 to 0.5 to 2.0
        saturation_value = 0.5 + intensity * 1.5
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * saturation_value, 0, 255)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    
    def _adjust_hue(self, frame: np.ndarray, intensity: float) -> np.ndarray:
        """Adjust hue of frame"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        # Convert intensity from 0-1 to -180 to 180
        hue_shift = (intensity - 0.5) * 360
        hsv[:, :, 0] = (hsv[:, :, 0] + hue_shift) % 180
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    
    def _apply_blur(self, frame: np.ndarray, intensity: float) -> np.ndarray:
        """Apply blur effect to frame"""
        # Convert intensity from 0-1 to kernel size 1-31
        kernel_size = int(1 + intensity * 30)
        if kernel_size % 2 == 0:
            kernel_size += 1
        return cv2.GaussianBlur(frame, (kernel_size, kernel_size), 0)
    
    def _apply_sharpen(self, frame: np.ndarray, intensity: float) -> np.ndarray:
        """Apply sharpen effect to frame"""
        # Create sharpening kernel
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]])
        
        # Apply kernel multiple times based on intensity
        iterations = int(1 + intensity * 3)
        result = frame.copy()
        for _ in range(iterations):
            result = cv2.filter2D(result, -1, kernel)
        
        return np.clip(result, 0, 255).astype(np.uint8)
    
    def _apply_grayscale(self, frame: np.ndarray) -> np.ndarray:
        """Convert frame to grayscale"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    
    def _apply_sepia(self, frame: np.ndarray) -> np.ndarray:
        """Apply sepia effect to frame"""
        # Sepia transformation matrix
        sepia_matrix = np.array([[0.393, 0.769, 0.189],
                                [0.349, 0.686, 0.168],
                                [0.272, 0.534, 0.131]])
        
        sepia_frame = cv2.transform(frame, sepia_matrix)
        return np.clip(sepia_frame, 0, 255).astype(np.uint8)
    
    def _apply_invert(self, frame: np.ndarray) -> np.ndarray:
        """Invert colors of frame"""
        return 255 - frame
    
    def _apply_mirror(self, frame: np.ndarray) -> np.ndarray:
        """Mirror frame horizontally"""
        return cv2.flip(frame, 1)
    
    def _apply_flip(self, frame: np.ndarray) -> np.ndarray:
        """Flip frame vertically"""
        return cv2.flip(frame, 0)
    
    def _apply_rotate(self, frame: np.ndarray, intensity: float) -> np.ndarray:
        """Rotate frame"""
        # Convert intensity from 0-1 to -180 to 180 degrees
        angle = (intensity - 0.5) * 360
        
        height, width = frame.shape[:2]
        center = (width // 2, height // 2)
        
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        return cv2.warpAffine(frame, rotation_matrix, (width, height))
    
    def process_video_with_effects(self, video_path: str, effects: List[Dict], output_path: str) -> bool:
        """
        Process video with multiple effects
        
        Args:
            video_path: Input video path
            effects: List of effects to apply
            output_path: Output video path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                print(f"Failed to open video: {video_path}")
                return False
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            print(f"Processing effects for video: {width}x{height}, {fps} fps, {total_frames} frames")
            print(f"Effects to apply: {len(effects)}")
            for effect in effects:
                print(f"  - {effect.get('name', 'Unknown')} (Intensity: {effect.get('intensity', 0)})")
            
            # Create video writer with proper codec
            if output_path.lower().endswith('.mp4'):
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            elif output_path.lower().endswith('.avi'):
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
            else:
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # Default to mp4v
            
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            if not out.isOpened():
                print(f"Failed to create output video writer: {output_path}")
                cap.release()
                return False
            
            frame_count = 0
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Apply all effects to the frame
                processed_frame = frame.copy()
                for effect in effects:
                    try:
                        processed_frame = self.apply_effect_to_frame(processed_frame, effect)
                    except Exception as e:
                        print(f"Error applying effect {effect.get('name', 'Unknown')}: {e}")
                        # Keep frame without this effect if it fails
                        continue
                
                # Write processed frame
                out.write(processed_frame)
                
                frame_count += 1
                if frame_count % 30 == 0:  # Progress update every 30 frames
                    progress = (frame_count / total_frames) * 100
                    print(f"Processing effects: {progress:.1f}% ({frame_count}/{total_frames})")
            
            cap.release()
            out.release()
            print(f"Effects processing completed: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error processing video with effects: {e}")
            return False
    
    def cut_video(self, input_path: str, output_path: str, start_time: float, end_time: float) -> bool:
        """
        Cut video from start_time to end_time
        
        Args:
            input_path: Input video file path
            output_path: Output video file path
            start_time: Start time in seconds
            end_time: End time in seconds
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Ensure input file exists
            if not os.path.exists(input_path):
                print(f"Input file does not exist: {input_path}")
                return False
            
            # Calculate duration
            duration = end_time - start_time
            if duration <= 0:
                print("Invalid duration: start_time must be less than end_time")
                return False
            
            # First try with copy mode (fastest)
            cmd = [
                'ffmpeg', '-i', input_path,
                '-ss', f"{start_time:.3f}",
                '-t', f"{duration:.3f}",
                '-c', 'copy',
                '-avoid_negative_ts', 'make_zero',
                '-y',
                output_path
            ]
            
            print(f"Trying fast cut with command: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"Video cut successfully: {output_path}")
                return True
            else:
                print(f"Fast cut failed, trying re-encode: {result.stderr}")
                
                # If copy mode fails, try re-encoding (slower but more compatible)
                cmd = [
                    'ffmpeg', '-i', input_path,
                    '-ss', f"{start_time:.3f}",
                    '-t', f"{duration:.3f}",
                    '-c:v', 'libx264',
                    '-c:a', 'aac',
                    '-preset', 'fast',
                    '-crf', '23',
                    '-y',
                    output_path
                ]
                
                print(f"Trying re-encode cut with command: {' '.join(cmd)}")
                result = subprocess.run(cmd, capture_output=True, text=True)
                
                if result.returncode == 0:
                    print(f"Video cut successfully (re-encoded): {output_path}")
                    return True
                else:
                    print(f"Re-encode cut also failed: {result.stderr}")
                    return False
                
        except Exception as e:
            print(f"Error cutting video: {e}")
            return False
    
    def split_video(self, input_path: str, output_dir: str, split_points: List[float]) -> List[str]:
        """
        Split video at specified time points
        
        Args:
            input_path: Input video file path
            output_dir: Output directory for split files
            split_points: List of time points to split at (in seconds)
        
        Returns:
            List[str]: List of output file paths
        """
        try:
            output_files = []
            
            # Get video duration
            duration = self.get_video_duration(input_path)
            if duration is None:
                return []
            
            # Add start and end points
            all_points = [0.0] + sorted(split_points) + [duration]
            
            # Create output directory if it doesn't exist
            os.makedirs(output_dir, exist_ok=True)
            
            # Split video at each point
            for i in range(len(all_points) - 1):
                start_time = all_points[i]
                end_time = all_points[i + 1]
                
                # Generate output filename
                output_filename = f"split_{i+1:03d}.mp4"
                output_path = os.path.join(output_dir, output_filename)
                
                # Cut this segment
                if self.cut_video(input_path, output_path, start_time, end_time):
                    output_files.append(output_path)
            
            return output_files
            
        except Exception as e:
            print(f"Error splitting video: {e}")
            return []
    
    def get_video_duration(self, video_path: str) -> Optional[float]:
        """
        Get video duration in seconds
        
        Args:
            video_path: Path to video file
        
        Returns:
            float: Duration in seconds, or None if error
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return None
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()
            
            if fps > 0:
                return frame_count / fps
            return None
            
        except Exception as e:
            print(f"Error getting video duration: {e}")
            return None
    
    def merge_videos(self, video_paths: List[str], output_path: str) -> bool:
        """
        Merge multiple videos
        
        Args:
            video_paths: List of video paths to merge
            output_path: Output video path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create temporary file list
            temp_list_path = tempfile.mktemp(suffix='.txt')
            with open(temp_list_path, 'w') as f:
                for video_path in video_paths:
                    f.write(f"file '{video_path}'\n")
            
            # Use FFmpeg for merging
            cmd = [
                'ffmpeg', '-f', 'concat',
                '-safe', '0',
                '-i', temp_list_path,
                '-c', 'copy',
                output_path,
                '-y'
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            # Clean up
            os.remove(temp_list_path)
            
            return result.returncode == 0
            
        except Exception as e:
            print(f"Error merging videos: {e}")
            return False
    
    def export_video(self, input_path: str, output_path: str, format: str = 'mp4', 
                    resolution: str = 'original', bitrate: str = 'medium') -> bool:
        """
        Export video with specified settings and proper compression
        
        Args:
            input_path: Input video path
            output_path: Output video path
            format: Output format (mp4, avi, mov, etc.)
            resolution: Output resolution
            bitrate: Output bitrate quality
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Ensure input file exists
            if not os.path.exists(input_path):
                print(f"Input file does not exist: {input_path}")
                return False
            
            # Determine resolution filter
            resolution_filter = ''
            if resolution != 'original':
                resolution_map = {
                    '1080p': '1920:1080',
                    '720p': '1280:720',
                    '480p': '854:480',
                    '360p': '640:360',
                    '240p': '426:240'
                }
                target_resolution = resolution_map.get(resolution.lower(), "1920:1080")
                resolution_filter = f'scale={target_resolution}:flags=lanczos'
            
            # Determine compression settings based on bitrate
            if bitrate == 'high':
                crf_value = '18'  # High quality
                preset = 'slow'   # Better compression
                audio_bitrate = '192k'
            elif bitrate == 'medium':
                crf_value = '23'  # Good quality
                preset = 'medium' # Balanced
                audio_bitrate = '128k'
            elif bitrate == 'low':
                crf_value = '28'  # Lower quality, smaller file
                preset = 'fast'   # Faster encoding
                audio_bitrate = '96k'
            else:
                crf_value = '23'
                preset = 'medium'
                audio_bitrate = '128k'
            
            # Determine codec based on format
            if format.lower() == 'mp4':
                video_codec = 'libx264'
                audio_codec = 'aac'
            elif format.lower() == 'avi':
                video_codec = 'libxvid'
                audio_codec = 'mp3'
            elif format.lower() == 'mov':
                video_codec = 'libx264'
                audio_codec = 'aac'
            elif format.lower() == 'mkv':
                video_codec = 'libx264'
                audio_codec = 'aac'
            elif format.lower() == 'webm':
                video_codec = 'libvpx'
                audio_codec = 'libvorbis'
            else:
                video_codec = 'libx264'
                audio_codec = 'aac'
            
            # Build FFmpeg command with proper compression
            cmd = ['ffmpeg', '-i', input_path]
            
            # Add video filters if needed
            if resolution_filter:
                cmd.extend(['-vf', resolution_filter])
            
            # Add encoding parameters for proper compression
            cmd.extend([
                '-c:v', video_codec,
                '-preset', preset,
                '-crf', crf_value,
                '-c:a', audio_codec,
                '-b:a', audio_bitrate,
                '-movflags', '+faststart',  # Optimize for web streaming
                '-y',  # Overwrite output file
                output_path
            ])
            
            print(f"Exporting video with settings:")
            print(f"  Format: {format}")
            print(f"  Resolution: {resolution}")
            print(f"  Quality: {bitrate} (CRF: {crf_value})")
            print(f"  Preset: {preset}")
            print(f"  Command: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Get file size information
                input_size = os.path.getsize(input_path) if os.path.exists(input_path) else 0
                output_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0
                
                if input_size > 0 and output_size > 0:
                    compression_ratio = (1 - output_size / input_size) * 100
                    print(f"Video exported successfully: {output_path}")
                    print(f"Compression: {compression_ratio:.1f}% reduction")
                    print(f"Input size: {input_size / (1024*1024):.1f} MB")
                    print(f"Output size: {output_size / (1024*1024):.1f} MB")
                else:
                    print(f"Video exported successfully: {output_path}")
                
                return True
            else:
                print(f"Error exporting video: {result.stderr}")
                
                # Try fallback with simpler settings
                print("Trying fallback export with simpler settings...")
                fallback_cmd = [
                    'ffmpeg', '-i', input_path,
                    '-c:v', 'libx264',
                    '-preset', 'fast',
                    '-crf', '28',
                    '-c:a', 'aac',
                    '-b:a', '128k',
                    '-y',
                    output_path
                ]
                
                fallback_result = subprocess.run(fallback_cmd, capture_output=True, text=True)
                
                if fallback_result.returncode == 0:
                    print(f"Video exported successfully with fallback settings: {output_path}")
                    return True
                else:
                    print(f"Fallback export also failed: {fallback_result.stderr}")
                    return False
                
        except Exception as e:
            print(f"Error exporting video: {e}")
            return False
    
    def compress_video(self, input_path: str, output_path: str, target_size_mb: float = 50.0) -> bool:
        """
        Compress video to target file size with optimal settings
        
        Args:
            input_path: Input video path
            output_path: Output video path
            target_size_mb: Target file size in MB
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Get input video info
            input_size = os.path.getsize(input_path)
            input_size_mb = input_size / (1024 * 1024)
            
            print(f"Input video size: {input_size_mb:.1f} MB")
            print(f"Target size: {target_size_mb:.1f} MB")
            
            # Calculate compression ratio needed
            compression_ratio = target_size_mb / input_size_mb
            
            if compression_ratio >= 1.0:
                print("Target size is larger than input size. No compression needed.")
                return self.export_video(input_path, output_path, 'mp4', 'original', 'high')
            
            # Determine CRF value based on compression ratio
            if compression_ratio < 0.1:  # Need 90%+ compression
                crf_value = '35'
                preset = 'ultrafast'
            elif compression_ratio < 0.25:  # Need 75%+ compression
                crf_value = '30'
                preset = 'veryfast'
            elif compression_ratio < 0.5:  # Need 50%+ compression
                crf_value = '28'
                preset = 'fast'
            elif compression_ratio < 0.75:  # Need 25%+ compression
                crf_value = '25'
                preset = 'medium'
            else:
                crf_value = '23'
                preset = 'medium'
            
            print(f"Using CRF: {crf_value}, Preset: {preset}")
            
            # Build compression command
            cmd = [
                'ffmpeg', '-i', input_path,
                '-c:v', 'libx264',
                '-preset', preset,
                '-crf', crf_value,
                '-c:a', 'aac',
                '-b:a', '96k',
                '-movflags', '+faststart',
                '-y',
                output_path
            ]
            
            print(f"Compression command: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                output_size = os.path.getsize(output_path)
                output_size_mb = output_size / (1024 * 1024)
                actual_compression = (1 - output_size / input_size) * 100
                
                print(f"Compression successful!")
                print(f"Output size: {output_size_mb:.1f} MB")
                print(f"Compression achieved: {actual_compression:.1f}%")
                
                return True
            else:
                print(f"Compression failed: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"Error compressing video: {e}")
            return False

    def apply_transition_to_frames(self, frame1: np.ndarray, frame2: np.ndarray, transition_type: str, progress: float) -> np.ndarray:
        """
        Apply transition effect between two frames
        
        Args:
            frame1: First frame
            frame2: Second frame
            transition_type: Type of transition
            progress: Transition progress (0.0 to 1.0)
            
        Returns:
            np.ndarray: Transition frame
        """
        try:
            if transition_type.lower() == 'fade in':
                return self._apply_fade_in(frame2, progress)
            elif transition_type.lower() == 'fade out':
                return self._apply_fade_out(frame1, progress)
            elif transition_type.lower() == 'cross fade':
                return self._apply_cross_fade(frame1, frame2, progress)
            elif transition_type.lower() == 'slide left':
                return self._apply_slide_left(frame1, frame2, progress)
            elif transition_type.lower() == 'slide right':
                return self._apply_slide_right(frame1, frame2, progress)
            elif transition_type.lower() == 'zoom in':
                # For zoom in, we zoom into the current frame (frame1)
                return self._apply_zoom_in(frame1, progress)
            elif transition_type.lower() == 'zoom out':
                # For zoom out, we zoom out from the current frame (frame1)
                return self._apply_zoom_out(frame1, progress)
            elif transition_type.lower() == 'dissolve':
                return self._apply_dissolve(frame1, frame2, progress)
            elif transition_type.lower() == 'wipe':
                return self._apply_wipe(frame1, frame2, progress)
            else:
                # Default to cross fade
                return self._apply_cross_fade(frame1, frame2, progress)
        except Exception as e:
            print(f"Error applying transition {transition_type}: {e}")
            return frame1
    
    def _apply_fade_in(self, frame: np.ndarray, progress: float) -> np.ndarray:
        """Apply fade in effect"""
        alpha = progress
        return (frame * alpha).astype(np.uint8)
    
    def _apply_fade_out(self, frame: np.ndarray, progress: float) -> np.ndarray:
        """Apply fade out effect"""
        alpha = 1.0 - progress
        return (frame * alpha).astype(np.uint8)
    
    def _apply_cross_fade(self, frame1: np.ndarray, frame2: np.ndarray, progress: float) -> np.ndarray:
        """Apply cross fade between two frames"""
        alpha1 = 1.0 - progress
        alpha2 = progress
        return (frame1 * alpha1 + frame2 * alpha2).astype(np.uint8)
    
    def _apply_slide_left(self, frame1: np.ndarray, frame2: np.ndarray, progress: float) -> np.ndarray:
        """Apply slide left transition"""
        height, width = frame1.shape[:2]
        slide_width = int(width * progress)
        
        result = frame1.copy()
        result[:, :slide_width] = frame2[:, -slide_width:]
        
        return result
    
    def _apply_slide_right(self, frame1: np.ndarray, frame2: np.ndarray, progress: float) -> np.ndarray:
        """Apply slide right transition"""
        height, width = frame1.shape[:2]
        slide_width = int(width * progress)
        
        result = frame1.copy()
        result[:, -slide_width:] = frame2[:, :slide_width]
        
        return result
    
    def _apply_zoom_in(self, frame: np.ndarray, progress: float) -> np.ndarray:
        """Apply zoom in effect"""
        height, width = frame.shape[:2]
        center_x, center_y = width // 2, height // 2
        
        # Calculate zoom factor (start at 1.0, zoom to 4.0 for more dramatic effect)
        zoom_factor = 1.0 + (progress * 3.0)
        
        # Calculate crop dimensions (inverse of zoom factor)
        crop_width = int(width / zoom_factor)
        crop_height = int(height / zoom_factor)
        
        # Ensure minimum size
        crop_width = max(crop_width, 1)
        crop_height = max(crop_height, 1)
        
        # Calculate crop region (center crop)
        x1 = center_x - crop_width // 2
        y1 = center_y - crop_height // 2
        x2 = x1 + crop_width
        y2 = y1 + crop_height
        
        # Ensure crop region is within frame bounds
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(width, x2)
        y2 = min(height, y2)
        
        # Ensure valid crop region
        if x2 <= x1 or y2 <= y1:
            return frame
        
        # Crop and resize back to original size
        cropped = frame[y1:y2, x1:x2]
        if cropped.size > 0:
            resized = cv2.resize(cropped, (width, height), interpolation=cv2.INTER_LINEAR)
            print(f"Zoom in: progress={progress:.2f}, zoom_factor={zoom_factor:.2f}, crop={crop_width}x{crop_height}")
            return resized
        else:
            return frame
    
    def _apply_zoom_out(self, frame: np.ndarray, progress: float) -> np.ndarray:
        """Apply zoom out effect"""
        height, width = frame.shape[:2]
        
        # Calculate zoom factor (start at 1.0, zoom to 4.0 for more dramatic effect)
        zoom_factor = 1.0 + (progress * 3.0)
        
        # Resize frame to larger size
        new_width = int(width * zoom_factor)
        new_height = int(height * zoom_factor)
        resized = cv2.resize(frame, (new_width, new_height), interpolation=cv2.INTER_LINEAR)
        
        # Create output frame with black background
        output = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Calculate center position in resized frame
        center_x, center_y = new_width // 2, new_height // 2
        
        # Calculate crop region to fit in output frame
        x1 = center_x - width // 2
        y1 = center_y - height // 2
        x2 = x1 + width
        y2 = y1 + height
        
        # Ensure crop region is within resized frame bounds
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(new_width, x2)
        y2 = min(new_height, y2)
        
        # Calculate output region
        out_x1 = 0
        out_y1 = 0
        out_x2 = x2 - x1
        out_y2 = y2 - y1
        
        # Ensure output region is within bounds
        out_x2 = min(out_x2, width)
        out_y2 = min(out_y2, height)
        
        # Copy resized frame to output
        if x2 > x1 and y2 > y1 and out_x2 > out_x1 and out_y2 > out_y1:
            output[out_y1:out_y2, out_x1:out_x2] = resized[y1:y2, x1:x2]
        
        print(f"Zoom out: progress={progress:.2f}, zoom_factor={zoom_factor:.2f}, resized={new_width}x{new_height}")
        return output
    
    def _apply_dissolve(self, frame1: np.ndarray, frame2: np.ndarray, progress: float) -> np.ndarray:
        """Apply dissolve transition"""
        # Create random noise mask
        height, width = frame1.shape[:2]
        mask = np.random.random((height, width))
        mask = (mask < progress).astype(np.float32)
        
        # Apply mask
        result = frame1 * (1 - mask[:, :, np.newaxis]) + frame2 * mask[:, :, np.newaxis]
        return result.astype(np.uint8)
    
    def _apply_wipe(self, frame1: np.ndarray, frame2: np.ndarray, progress: float) -> np.ndarray:
        """Apply wipe transition (horizontal)"""
        height, width = frame1.shape[:2]
        wipe_width = int(width * progress)
        
        result = frame1.copy()
        result[:, :wipe_width] = frame2[:, :wipe_width]
        
        return result
    
    def process_video_with_transitions(self, video_path: str, transitions: List[Dict], output_path: str) -> bool:
        """
        Process video with transitions
        
        Args:
            video_path: Input video path
            transitions: List of transition dictionaries
            output_path: Output video path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                print(f"Failed to open video: {video_path}")
                return False
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            print(f"Processing transitions for video: {width}x{height}, {fps} fps, {total_frames} frames")
            print(f"Transitions to apply: {len(transitions)}")
            for transition in transitions:
                print(f"  - {transition.get('name', 'Unknown')} at frames {transition.get('start_frame', 0)}-{transition.get('end_frame', 0)}")
            
            # Create video writer with proper codec
            if output_path.lower().endswith('.mp4'):
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            elif output_path.lower().endswith('.avi'):
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
            else:
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')  # Default to mp4v
            
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            if not out.isOpened():
                print(f"Failed to create output video writer: {output_path}")
                cap.release()
                return False
            
            frame_count = 0
            
            # Process frames with transitions (streaming approach to avoid memory issues)
            print("Applying transitions...")
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                processed_frame = frame.copy()
                
                # Apply transitions if any
                for transition in transitions:
                    transition_start = transition.get('start_frame', 0)
                    transition_end = transition.get('end_frame', total_frames)
                    transition_duration = transition_end - transition_start
                    
                    if transition_start <= frame_count < transition_end and transition_duration > 0:
                        # Calculate transition progress
                        progress = (frame_count - transition_start) / transition_duration
                        progress = max(0.0, min(1.0, progress))  # Clamp to 0-1
                        
                        # Get next frame for transition (read ahead)
                        next_frame_pos = cap.get(cv2.CAP_PROP_POS_FRAMES)
                        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_count + 1)
                        ret_next, next_frame = cap.read()
                        cap.set(cv2.CAP_PROP_POS_FRAMES, next_frame_pos)
                        
                        if ret_next:
                            # Apply transition
                            try:
                                print(f"Applying {transition['name']} transition at frame {frame_count}, progress: {progress:.2f}")
                                processed_frame = self.apply_transition_to_frames(
                                    frame, next_frame, transition['name'], progress
                                )
                                print(f"Successfully applied {transition['name']} at frame {frame_count}")
                            except Exception as e:
                                print(f"Error applying transition {transition['name']}: {e}")
                                import traceback
                                traceback.print_exc()
                                # Keep original frame if transition fails
                                processed_frame = frame
                
                # Write processed frame
                out.write(processed_frame)
                
                frame_count += 1
                if frame_count % 30 == 0:  # Progress update every 30 frames
                    progress = (frame_count / total_frames) * 100
                    print(f"Processing transitions: {progress:.1f}% ({frame_count}/{total_frames})")
            
            cap.release()
            out.release()
            print(f"Transitions processing completed: {output_path}")
            return True
            
        except Exception as e:
            print(f"Error processing video with transitions: {e}")
            return False
