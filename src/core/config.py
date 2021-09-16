"""
Configuration management for the USB Device Manager application.
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict


@dataclass
class CryptlexConfig:
    """Cryptlex API configuration."""
    api_key: str = ""
    base_url: str = "https://api.cryptlex.com/v3"
    product_id: str = ""


@dataclass
class DownloadConfig:
    """Download server configuration."""
    base_url: str = "https://downloads.example.com"
    public_key_path: str = "keys/public.pem"
    timeout: int = 30


@dataclass
class SecurityConfig:
    """Security-related configuration."""
    encryption_key_path: str = "keys/encryption.key"
    license_cache_path: str = "data/licenses.json"
    max_retry_attempts: int = 3


class Config:
    """Main configuration manager."""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration.
        
        Args:
            config_path: Path to configuration file. If None, uses default location.
        """
        self.config_path = config_path or self._get_default_config_path()
        self.cryptlex = CryptlexConfig()
        self.download = DownloadConfig()
        self.security = SecurityConfig()
        
        # Create necessary directories
        self._create_directories()
        
        # Load existing configuration
        self.load()
    
    def _get_default_config_path(self) -> str:
        """Get default configuration file path."""
        app_data = Path.home() / ".usb_device_manager"
        app_data.mkdir(exist_ok=True)
        return str(app_data / "config.json")
    
    def _create_directories(self):
        """Create necessary directories."""
        directories = [
            Path(self.security.encryption_key_path).parent,
            Path(self.security.license_cache_path).parent,
            Path(self.download.public_key_path).parent
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def load(self):
        """Load configuration from file."""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    data = json.load(f)
                
                # Update configurations
                if 'cryptlex' in data:
                    self.cryptlex = CryptlexConfig(**data['cryptlex'])
                if 'download' in data:
                    self.download = DownloadConfig(**data['download'])
                if 'security' in data:
                    self.security = SecurityConfig(**data['security'])
                    
            except (json.JSONDecodeError, KeyError, TypeError) as e:
                print(f"Error loading configuration: {e}")
                # Use default configuration
    
    def save(self):
        """Save configuration to file."""
        data = {
            'cryptlex': asdict(self.cryptlex),
            'download': asdict(self.download),
            'security': asdict(self.security)
        }
        
        try:
            with open(self.config_path, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving configuration: {e}")
    
    def update_cryptlex_config(self, api_key: str, product_id: str):
        """Update Cryptlex configuration."""
        self.cryptlex.api_key = api_key
        self.cryptlex.product_id = product_id
        self.save()
    
    def update_download_config(self, base_url: str, public_key_path: str):
        """Update download configuration."""
        self.download.base_url = base_url
        self.download.public_key_path = public_key_path
        self.save()


