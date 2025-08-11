#!/usr/bin/env python3
"""
Test script for zoom transitions
"""

import cv2
import numpy as np
import sys
import os

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.video_processor import VideoProcessor

def test_zoom_transitions():
    """Test zoom transitions with a simple test frame"""
    
    # Create a test frame (simple colored rectangle)
    height, width = 480, 640
    test_frame = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Draw a colored rectangle in the center
    center_x, center_y = width // 2, height // 2
    rect_size = 100
    test_frame[center_y-rect_size//2:center_y+rect_size//2, 
               center_x-rect_size//2:center_x+rect_size//2] = [0, 255, 0]  # Green
    
    # Add some text
    cv2.putText(test_frame, "ZOOM TEST", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    # Create video processor
    processor = VideoProcessor()
    
    print("Testing zoom transitions...")
    
    # Test zoom in
    print("\n=== Testing Zoom In ===")
    for progress in [0.0, 0.25, 0.5, 0.75, 1.0]:
        zoomed_frame = processor._apply_zoom_in(test_frame, progress)
        print(f"Progress {progress:.2f}: Frame shape {zoomed_frame.shape}")
        
        # Save test frame
        output_path = f"test_zoom_in_{int(progress*100):02d}.png"
        cv2.imwrite(output_path, zoomed_frame)
        print(f"Saved: {output_path}")
    
    # Test zoom out
    print("\n=== Testing Zoom Out ===")
    for progress in [0.0, 0.25, 0.5, 0.75, 1.0]:
        zoomed_frame = processor._apply_zoom_out(test_frame, progress)
        print(f"Progress {progress:.2f}: Frame shape {zoomed_frame.shape}")
        
        # Save test frame
        output_path = f"test_zoom_out_{int(progress*100):02d}.png"
        cv2.imwrite(output_path, zoomed_frame)
        print(f"Saved: {output_path}")
    
    print("\nZoom transition test completed!")
    print("Check the generated PNG files to see the zoom effects.")

if __name__ == "__main__":
    test_zoom_transitions()
