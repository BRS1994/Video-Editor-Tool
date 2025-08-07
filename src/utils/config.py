"""
Configuration management for the Video Editor Tool
"""

import configparser
import json
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """Configuration manager for the Video Editor Tool"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration
        
        Args:
            config_file: Path to configuration file (optional)
        """
        self.config_file = config_file or "config.ini"
        self.config = configparser.ConfigParser()
        self.load_config()
    
    def load_config(self):
        """Load configuration from file"""
        try:
            if Path(self.config_file).exists():
                self.config.read(self.config_file)
            else:
                self.create_default_config()
        except Exception as e:
            print(f"Error loading config: {e}")
            self.create_default_config()
    
    def create_default_config(self):
        """Create default configuration"""
        self.config['General'] = {
            'theme': 'default',
            'language': 'en',
            'auto_save': 'true',
            'auto_save_interval': '300'
        }
        
        self.config['Video'] = {
            'default_format': 'mp4',
            'default_quality': 'high',
            'default_fps': '30',
            'temp_directory': 'temp'
        }
        
        self.config['Audio'] = {
            'default_format': 'mp3',
            'default_bitrate': '192',
            'default_sample_rate': '44100'
        }
        
        self.config['Export'] = {
            'default_output_dir': '',
            'overwrite_existing': 'false',
            'show_progress': 'true'
        }
        
        self.config['UI'] = {
            'window_width': '1200',
            'window_height': '800',
            'timeline_height': '200',
            'preview_width': '640',
            'preview_height': '480'
        }
        
        self.save_config()
    
    def save_config(self):
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as configfile:
                self.config.write(configfile)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def get(self, section: str, key: str, default: Any = None) -> Any:
        """
        Get configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            default: Default value if not found
            
        Returns:
            Configuration value
        """
        try:
            return self.config.get(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError):
            return default
    
    def getint(self, section: str, key: str, default: int = 0) -> int:
        """
        Get integer configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            default: Default value if not found
            
        Returns:
            Integer configuration value
        """
        try:
            return self.config.getint(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            return default
    
    def getboolean(self, section: str, key: str, default: bool = False) -> bool:
        """
        Get boolean configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            default: Default value if not found
            
        Returns:
            Boolean configuration value
        """
        try:
            return self.config.getboolean(section, key)
        except (configparser.NoSectionError, configparser.NoOptionError, ValueError):
            return default
    
    def set(self, section: str, key: str, value: str):
        """
        Set configuration value
        
        Args:
            section: Configuration section
            key: Configuration key
            value: Configuration value
        """
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, key, str(value))
        self.save_config()
    
    def get_all_settings(self) -> Dict[str, Dict[str, Any]]:
        """
        Get all configuration settings
        
        Returns:
            Dictionary containing all configuration settings
        """
        settings = {}
        for section in self.config.sections():
            settings[section] = {}
            for key, value in self.config.items(section):
                settings[section][key] = value
        return settings
    
    def reset_to_defaults(self):
        """Reset configuration to default values"""
        self.config.clear()
        self.create_default_config()
