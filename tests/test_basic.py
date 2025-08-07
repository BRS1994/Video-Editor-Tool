"""
Basic tests for Video Editor Tool
"""

import unittest
import sys
from pathlib import Path

# Add src to path for testing
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from utils.file_utils import format_duration, format_file_size
from utils.config import Config


class TestFileUtils(unittest.TestCase):
    """Test file utility functions"""
    
    def test_format_duration(self):
        """Test duration formatting"""
        self.assertEqual(format_duration(0), "00:00")
        self.assertEqual(format_duration(65), "01:05")
        self.assertEqual(format_duration(3661), "01:01:01")
    
    def test_format_file_size(self):
        """Test file size formatting"""
        self.assertEqual(format_file_size(1024), "1.0 KB")
        self.assertEqual(format_file_size(1048576), "1.0 MB")
        self.assertEqual(format_file_size(1073741824), "1.0 GB")


class TestConfig(unittest.TestCase):
    """Test configuration management"""
    
    def setUp(self):
        """Set up test configuration"""
        self.config = Config("test_config.ini")
    
    def test_default_config(self):
        """Test default configuration values"""
        self.assertEqual(self.config.get('General', 'theme'), 'default')
        self.assertEqual(self.config.get('Video', 'default_format'), 'mp4')
        self.assertEqual(self.config.getint('UI', 'window_width'), 1200)
    
    def test_set_get(self):
        """Test setting and getting configuration values"""
        self.config.set('Test', 'value', 'test_value')
        self.assertEqual(self.config.get('Test', 'value'), 'test_value')
    
    def tearDown(self):
        """Clean up test files"""
        import os
        if os.path.exists("test_config.ini"):
            os.remove("test_config.ini")


if __name__ == '__main__':
    unittest.main()
