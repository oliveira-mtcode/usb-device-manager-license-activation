#!/usr/bin/env python3
"""
Setup script for USB Device Manager environment.
"""

import os
import sys
import subprocess
from pathlib import Path


def create_directories():
    """Create necessary directories."""
    directories = [
        "keys",
        "data", 
        "logs",
        "packages"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"Created directory: {directory}")


def install_dependencies():
    """Install required dependencies."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Dependencies installed successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error installing dependencies: {e}")
        return False
    return True


def create_sample_config():
    """Create sample configuration file."""
    config_content = """{
  "cryptlex": {
    "api_key": "YOUR_CRYPTLEX_API_KEY_HERE",
    "base_url": "https://api.cryptlex.com/v3",
    "product_id": "YOUR_PRODUCT_ID_HERE"
  },
  "download": {
    "base_url": "https://downloads.example.com",
    "public_key_path": "keys/public.pem",
    "timeout": 30
  },
  "security": {
    "encryption_key_path": "keys/encryption.key",
    "license_cache_path": "data/licenses.json",
    "max_retry_attempts": 3
  }
}"""
    
    config_path = Path.home() / ".usb_device_manager" / "config.json"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    
    if not config_path.exists():
        with open(config_path, 'w') as f:
            f.write(config_content)
        print(f"Sample configuration created: {config_path}")
        print("Please edit the configuration file with your actual API keys and settings.")
    else:
        print(f"Configuration file already exists: {config_path}")


def generate_sample_keys():
    """Generate sample RSA keys."""
    try:
        subprocess.check_call([sys.executable, "scripts/generate_keys.py"])
        print("Sample RSA keys generated successfully!")
    except subprocess.CalledProcessError as e:
        print(f"Error generating keys: {e}")
        return False
    return True


def main():
    """Main setup function."""
    print("Setting up USB Device Manager environment...")
    print("=" * 50)
    
    # Create directories
    print("\n1. Creating directories...")
    create_directories()
    
    # Install dependencies
    print("\n2. Installing dependencies...")
    if not install_dependencies():
        print("Failed to install dependencies. Please install manually.")
        return False
    
    # Create sample configuration
    print("\n3. Creating sample configuration...")
    create_sample_config()
    
    # Generate sample keys
    print("\n4. Generating sample RSA keys...")
    if not generate_sample_keys():
        print("Failed to generate keys. Please run scripts/generate_keys.py manually.")
    
    print("\n" + "=" * 50)
    print("Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit ~/.usb_device_manager/config.json with your API keys")
    print("2. Run 'python main.py' to start the application")
    print("3. Connect your USB device and configure the target device")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
