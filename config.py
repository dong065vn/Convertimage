"""
Configuration Management Module
Quản lý cấu hình ứng dụng và bảo mật API keys
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional
import base64


class Config:
    """Quản lý cấu hình ứng dụng"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config_data: Dict[str, Any] = {}
        self._load_defaults()
        self.load()
    
    def _load_defaults(self):
        """Load default configuration"""
        self.config_data = {
            "app_name": "Image Converter Pro",
            "version": "2.0",
            "theme": "light",
            "language": "vi",
            "output_dir": "",
            "auto_save": True,
            "auto_save_interval": 300,  # seconds
            "log_level": "INFO",
            "max_image_size": 10485760,  # 10MB
            "supported_formats": ["png", "jpg", "jpeg", "bmp", "gif", "tiff", "webp"],
            "export_include_metadata": True,
            "default_quality": 95,
            "window_geometry": {
                "width": 1320,
                "height": 900,
                "x": None,
                "y": None
            },
            "shortcuts": {
                "upload_pdf": "Ctrl+O",
                "convert": "Ctrl+R",
                "export_docx": "Ctrl+S",
                "copy": "Ctrl+Shift+C",
                "clear": "Ctrl+D"
            },
            "recent_files": [],
            "max_recent_files": 10
        }
    
    def load(self) -> bool:
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_data = json.load(f)
                    # Merge with defaults
                    self._merge_config(loaded_data)
                return True
        except Exception as e:
            print(f"Error loading config: {e}")
        return False
    
    def _merge_config(self, loaded_data: Dict[str, Any]):
        """Merge loaded config with defaults"""
        for key, value in loaded_data.items():
            if key in self.config_data:
                if isinstance(value, dict) and isinstance(self.config_data[key], dict):
                    self.config_data[key].update(value)
                else:
                    self.config_data[key] = value
    
    def save(self) -> bool:
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving config: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        keys = key.split('.')
        value = self.config_data
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> bool:
        """Set configuration value"""
        try:
            keys = key.split('.')
            config = self.config_data
            
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            config[keys[-1]] = value
            return self.save()
        except Exception as e:
            print(f"Error setting config: {e}")
            return False
    
    def add_recent_file(self, file_path: str):
        """Add file to recent files list"""
        recent = self.get("recent_files", [])
        
        # Remove if already exists
        if file_path in recent:
            recent.remove(file_path)
        
        # Add to beginning
        recent.insert(0, file_path)
        
        # Limit size
        max_recent = self.get("max_recent_files", 10)
        recent = recent[:max_recent]
        
        self.set("recent_files", recent)


class SecureKeyManager:
    """Quản lý bảo mật API keys"""
    
    def __init__(self, key_file: str = ".api_keys"):
        self.key_file = key_file
        self.keys: Dict[str, str] = {}
        self.load()
    
    def _encode(self, text: str) -> str:
        """Simple encoding (not cryptographically secure)"""
        return base64.b64encode(text.encode()).decode()
    
    def _decode(self, encoded: str) -> str:
        """Simple decoding"""
        try:
            return base64.b64decode(encoded.encode()).decode()
        except Exception:
            return ""
    
    def load(self) -> bool:
        """Load API keys from file"""
        try:
            if os.path.exists(self.key_file):
                with open(self.key_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for service, encoded_key in data.items():
                        self.keys[service] = self._decode(encoded_key)
                return True
        except Exception as e:
            print(f"Error loading keys: {e}")
        return False
    
    def save(self) -> bool:
        """Save API keys to file"""
        try:
            data = {service: self._encode(key) for service, key in self.keys.items()}
            with open(self.key_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving keys: {e}")
            return False
    
    def get_key(self, service: str) -> Optional[str]:
        """Get API key for service"""
        return self.keys.get(service)
    
    def set_key(self, service: str, key: str) -> bool:
        """Set API key for service"""
        self.keys[service] = key
        return self.save()
    
    def remove_key(self, service: str) -> bool:
        """Remove API key for service"""
        if service in self.keys:
            del self.keys[service]
            return self.save()
        return False
