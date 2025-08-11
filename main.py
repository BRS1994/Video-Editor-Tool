#!/usr/bin/env python3
"""
Video Editor Tool - Main Application Entry Point
"""
import sys
import os
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

# Add the src directory to the Python path
SRC_PATH = (Path(__file__).parent / "src").resolve()
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

try:

    from src.gui.main_window import MainWindow
    from src.utils.config import Config
    from src.utils.file_utils import check_dependencies
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Please ensure all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)


def main():
    """Main application entry point"""
    try:
        # Check if required dependencies are available
        if not check_dependencies():
            messagebox.showerror(
                "Dependency Error",
                "FFmpeg is not installed or not found in PATH.\n"
                "Please install FFmpeg to use this application."
            )
            return

        # Load configuration
        config = Config()
        
        # Create and configure the main window
        root = tk.Tk()
        root.title("Video Editor Tool")
        root.geometry("1200x800")
        root.minsize(800, 600)
        
        # Set application icon if available
        icon_path = Path(__file__).parent / "assets" / "icons" / "app_icon.ico"
        if icon_path.exists():
            root.iconbitmap(icon_path)
        
        # Create the main application window
        app = MainWindow(root, config)
        
        # Start the application
        root.mainloop()
        
    except Exception as e:
        messagebox.showerror(
            "Application Error",
            f"An error occurred while starting the application:\n{str(e)}"
        )
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
