"""
File utility functions for the Video Editor Tool
"""

import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple
import tkinter as tk
from tkinter import filedialog, messagebox


def check_dependencies() -> bool:
    """
    Check if required external dependencies are available
    
    Returns:
        bool: True if all dependencies are available, False otherwise
    """
    # Check for FFmpeg
    if not check_ffmpeg():
        return False
    
    return True


def check_ffmpeg() -> bool:
    """
    Check if FFmpeg is installed and accessible
    
    Returns:
        bool: True if FFmpeg is available, False otherwise
    """
    try:
        result = subprocess.run(
            ['ffmpeg', '-version'], 
            capture_output=True, 
            text=True, 
            timeout=10
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return False


def get_supported_video_formats() -> List[str]:
    """
    Get list of supported video file formats
    
    Returns:
        List[str]: List of supported video file extensions
    """
    return [
        '.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', 
        '.webm', '.m4v', '.3gp', '.ogv', '.ts', '.mts'
    ]


def get_supported_audio_formats() -> List[str]:
    """
    Get list of supported audio file formats
    
    Returns:
        List[str]: List of supported audio file extensions
    """
    return [
        '.mp3', '.wav', '.aac', '.ogg', '.wma', '.flac', 
        '.m4a', '.ac3', '.opus'
    ]


def select_video_file(parent: tk.Tk) -> Optional[str]:
    """
    Open file dialog to select a video file
    
    Args:
        parent: Parent tkinter window
        
    Returns:
        Optional[str]: Selected file path or None if cancelled
    """
    file_path = filedialog.askopenfilename(
        parent=parent,
        title="Select Video File",
        filetypes=[
            ("Video files", "*.mp4 *.avi *.mov *.mkv *.wmv *.flv *.webm *.m4v *.3gp *.ogv *.ts *.mts"),
            ("All files", "*.*")
        ]
    )
    return file_path if file_path else None


def select_audio_file(parent: tk.Tk) -> Optional[str]:
    """
    Open file dialog to select an audio file
    
    Args:
        parent: Parent tkinter window
        
    Returns:
        Optional[str]: Selected file path or None if cancelled
    """
    file_path = filedialog.askopenfilename(
        parent=parent,
        title="Select Audio File",
        filetypes=[
            ("Audio files", "*.mp3 *.wav *.aac *.ogg *.wma *.flac *.m4a *.ac3 *.opus"),
            ("All files", "*.*")
        ]
    )
    return file_path if file_path else None


def select_save_file(parent: tk.Tk, default_name: str = "output.mp4") -> Optional[str]:
    """
    Open file dialog to select save location
    
    Args:
        parent: Parent tkinter window
        default_name: Default filename
        
    Returns:
        Optional[str]: Selected file path or None if cancelled
    """
    file_path = filedialog.asksaveasfilename(
        parent=parent,
        title="Save Video As",
        defaultextension=".mp4",
        initialvalue=default_name,
        filetypes=[
            ("MP4 files", "*.mp4"),
            ("AVI files", "*.avi"),
            ("MOV files", "*.mov"),
            ("MKV files", "*.mkv"),
            ("All files", "*.*")
        ]
    )
    return file_path if file_path else None


def get_file_info(file_path: str) -> Optional[dict]:
    """
    Get basic information about a video file using FFmpeg
    
    Args:
        file_path: Path to the video file
        
    Returns:
        Optional[dict]: File information or None if error
    """
    try:
        cmd = [
            'ffprobe', 
            '-v', 'quiet', 
            '-print_format', 'json', 
            '-show_format', 
            '-show_streams', 
            file_path
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            import json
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
        print(f"Error getting file info: {e}")
        return None


def create_temp_directory() -> Path:
    """
    Create a temporary directory for processing files
    
    Returns:
        Path: Path to the created temporary directory
    """
    import tempfile
    temp_dir = Path(tempfile.mkdtemp(prefix="video_editor_"))
    return temp_dir


def cleanup_temp_files(temp_dir: Path):
    """
    Clean up temporary files and directories
    
    Args:
        temp_dir: Path to temporary directory to clean up
    """
    try:
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
    except Exception as e:
        print(f"Error cleaning up temp files: {e}")


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to HH:MM:SS format
    
    Args:
        seconds: Duration in seconds
        
    Returns:
        str: Formatted duration string
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in bytes to human readable format
    
    Args:
        size_bytes: Size in bytes
        
    Returns:
        str: Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def test_ffmpeg_functionality():
    """Test if FFmpeg is working properly for video operations"""
    try:
        import subprocess
        
        # Test basic FFmpeg functionality
        result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
        if result.returncode != 0:
            return False, "FFmpeg not found or not working"
        
        # Test if FFmpeg can handle video operations
        result = subprocess.run(['ffmpeg', '-f', 'lavfi', '-i', 'testsrc=duration=1:size=320x240:rate=1', '-f', 'null', '-'], capture_output=True, text=True)
        if result.returncode != 0:
            return False, "FFmpeg cannot process video"
        
        return True, "FFmpeg is working properly"
        
    except Exception as e:
        return False, f"FFmpeg test failed: {str(e)}"
