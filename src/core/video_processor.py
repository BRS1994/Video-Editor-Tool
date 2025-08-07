"""
Video processing core functionality
"""

import subprocess
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any, List
import json


class VideoProcessor:
    """Core video processing functionality"""
    
    def __init__(self):
        """Initialize video processor"""
        self.temp_dir = None
        self.current_video = None
        self.video_info = None
    
    def load_video(self, video_path: str) -> bool:
        """
        Load a video file for processing
        
        Args:
            video_path: Path to video file
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            self.current_video = video_path
            self.video_info = self.get_video_info(video_path)
            return True
        except Exception as e:
            print(f"Error loading video: {e}")
            return False
    
    def get_video_info(self, video_path: str) -> Optional[Dict[str, Any]]:
        """
        Get video file information using FFprobe
        
        Args:
            video_path: Path to video file
            
        Returns:
            Optional[Dict]: Video information or None if error
        """
        try:
            cmd = [
                'ffprobe',
                '-v', 'quiet',
                '-print_format', 'json',
                '-show_format',
                '-show_streams',
                video_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                info = json.loads(result.stdout)
                
                # Extract basic info
                format_info = info.get('format', {})
                streams = info.get('streams', [])
                
                video_stream = next((s for s in streams if s['codec_type'] == 'video'), None)
                audio_stream = next((s for s in streams if s['codec_type'] == 'audio'), None)
                
                return {
                    'duration': float(format_info.get('duration', 0)),
                    'size': int(format_info.get('size', 0)),
                    'bitrate': int(format_info.get('bit_rate', 0)),
                    'video_codec': video_stream.get('codec_name') if video_stream else None,
                    'audio_codec': audio_stream.get('codec_name') if audio_stream else None,
                    'width': video_stream.get('width') if video_stream else None,
                    'height': video_stream.get('height') if video_stream else None,
                    'fps': eval(video_stream.get('r_frame_rate', '0/1')) if video_stream else None
                }
        except Exception as e:
            print(f"Error getting video info: {e}")
            return None
    
    def cut_video(self, start_time: float, end_time: float, output_path: str) -> bool:
        """
        Cut video to specified time range
        
        Args:
            start_time: Start time in seconds
            end_time: End time in seconds
            output_path: Output file path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            duration = end_time - start_time
            
            cmd = [
                'ffmpeg',
                '-i', self.current_video,
                '-ss', str(start_time),
                '-t', str(duration),
                '-c', 'copy',
                '-avoid_negative_ts', 'make_zero',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except Exception as e:
            print(f"Error cutting video: {e}")
            return False
    
    def merge_videos(self, video_paths: List[str], output_path: str) -> bool:
        """
        Merge multiple video files
        
        Args:
            video_paths: List of video file paths
            output_path: Output file path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Create file list for FFmpeg
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
                for video_path in video_paths:
                    f.write(f"file '{video_path}'\n")
                file_list_path = f.name
            
            cmd = [
                'ffmpeg',
                '-f', 'concat',
                '-safe', '0',
                '-i', file_list_path,
                '-c', 'copy',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            
            # Clean up temp file
            Path(file_list_path).unlink()
            
            return result.returncode == 0
        except Exception as e:
            print(f"Error merging videos: {e}")
            return False
    
    def apply_effect(self, effect_name: str, parameters: Dict[str, Any], output_path: str) -> bool:
        """
        Apply video effect
        
        Args:
            effect_name: Name of effect to apply
            parameters: Effect parameters
            output_path: Output file path
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if effect_name == 'brightness':
                return self._apply_brightness(parameters.get('value', 0), output_path)
            elif effect_name == 'contrast':
                return self._apply_contrast(parameters.get('value', 1.0), output_path)
            elif effect_name == 'saturation':
                return self._apply_saturation(parameters.get('value', 1.0), output_path)
            elif effect_name == 'blur':
                return self._apply_blur(parameters.get('radius', 5), output_path)
            else:
                print(f"Unknown effect: {effect_name}")
                return False
        except Exception as e:
            print(f"Error applying effect: {e}")
            return False
    
    def _apply_brightness(self, value: float, output_path: str) -> bool:
        """Apply brightness adjustment"""
        try:
            cmd = [
                'ffmpeg',
                '-i', self.current_video,
                '-vf', f'eq=brightness={value}',
                '-c:a', 'copy',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except Exception as e:
            print(f"Error applying brightness: {e}")
            return False
    
    def _apply_contrast(self, value: float, output_path: str) -> bool:
        """Apply contrast adjustment"""
        try:
            cmd = [
                'ffmpeg',
                '-i', self.current_video,
                '-vf', f'eq=contrast={value}',
                '-c:a', 'copy',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except Exception as e:
            print(f"Error applying contrast: {e}")
            return False
    
    def _apply_saturation(self, value: float, output_path: str) -> bool:
        """Apply saturation adjustment"""
        try:
            cmd = [
                'ffmpeg',
                '-i', self.current_video,
                '-vf', f'eq=saturation={value}',
                '-c:a', 'copy',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except Exception as e:
            print(f"Error applying saturation: {e}")
            return False
    
    def _apply_blur(self, radius: int, output_path: str) -> bool:
        """Apply blur effect"""
        try:
            cmd = [
                'ffmpeg',
                '-i', self.current_video,
                '-vf', f'boxblur={radius}:{radius}',
                '-c:a', 'copy',
                output_path
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            return result.returncode == 0
        except Exception as e:
            print(f"Error applying blur: {e}")
            return False
    
    def export_video(self, output_path: str, format: str = 'mp4', quality: str = 'high') -> bool:
        """
        Export video with specified settings
        
        Args:
            output_path: Output file path
            format: Output format
            quality: Output quality (low, medium, high)
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Quality settings
            quality_settings = {
                'low': ['-crf', '28'],
                'medium': ['-crf', '23'],
                'high': ['-crf', '18']
            }
            
            cmd = [
                'ffmpeg',
                '-i', self.current_video,
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-preset', 'medium'
            ] + quality_settings.get(quality, quality_settings['medium']) + [output_path]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            return result.returncode == 0
        except Exception as e:
            print(f"Error exporting video: {e}")
            return False
