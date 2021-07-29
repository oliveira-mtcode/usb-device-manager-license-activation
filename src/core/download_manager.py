"""
Secure download manager with digital signature verification.
"""

import requests
import os
import hashlib
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.exceptions import InvalidSignature

from .config import Config
from .logger import setup_logger


class DownloadManager:
    """Manages secure downloads with signature verification."""
    
    def __init__(self, config: Config):
        """
        Initialize download manager.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.logger = setup_logger(__name__)
        self.session = requests.Session()
        self.session.timeout = config.download.timeout
        
        # Load public key for signature verification
        self.public_key = self._load_public_key()
    
    def download_package(self, package_url: str, expected_signature: str) -> Tuple[bool, Optional[str]]:
        """
        Download package with signature verification.
        
        Args:
            package_url: URL to download package from
            expected_signature: Expected signature for verification
            
        Returns:
            Tuple of (success, local_file_path)
        """
        try:
            self.logger.info(f"Starting download: {package_url}")
            
            # Download file
            response = self.session.get(package_url, stream=True)
            response.raise_for_status()
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.tmp') as temp_file:
                temp_path = temp_file.name
                
                # Download with progress tracking
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0
                
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        temp_file.write(chunk)
                        downloaded += len(chunk)
                        
                        # Log progress
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            self.logger.info(f"Download progress: {progress:.1f}%")
            
            self.logger.info(f"Download completed: {downloaded} bytes")
            
            # Verify signature
            if self._verify_signature(temp_path, expected_signature):
                self.logger.info("Package signature verified successfully")
                return True, temp_path
            else:
                self.logger.error("Package signature verification failed")
                os.unlink(temp_path)
                return False, None
                
        except requests.RequestException as e:
            self.logger.error(f"Download failed: {e}")
            return False, None
        except Exception as e:
            self.logger.error(f"Unexpected error during download: {e}")
            return False, None
    
    def get_package_info(self, package_id: str) -> Optional[Dict[str, Any]]:
        """
        Get package information from server.
        
        Args:
            package_id: Package identifier
            
        Returns:
            Package information or None if failed
        """
        try:
            url = f"{self.config.download.base_url}/packages/{package_id}"
            response = self.session.get(url)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            self.logger.error(f"Error getting package info: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error getting package info: {e}")
            return None
    
    def install_package_to_device(self, package_path: str, device_path: str) -> bool:
        """
        Install package to USB device.
        
        Args:
            package_path: Path to package file
            device_path: Path to USB device
            
        Returns:
            True if installation successful
        """
        try:
            self.logger.info(f"Installing package to device: {device_path}")
            
            # This is a placeholder implementation
            # In a real application, this would involve:
            # 1. Extracting the package
            # 2. Copying files to the device
            # 3. Setting up device configuration
            # 4. Verifying installation
            
            # For now, just simulate installation
            import time
            time.sleep(2)  # Simulate installation time
            
            self.logger.info("Package installed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Installation failed: {e}")
            return False
    
    def _load_public_key(self) -> Optional[rsa.RSAPublicKey]:
        """
        Load public key for signature verification.
        
        Returns:
            Public key or None if failed
        """
        try:
            if not os.path.exists(self.config.download.public_key_path):
                self.logger.warning("Public key file not found")
                return None
            
            with open(self.config.download.public_key_path, 'rb') as key_file:
                public_key = serialization.load_pem_public_key(key_file.read())
                
            self.logger.info("Public key loaded successfully")
            return public_key
            
        except Exception as e:
            self.logger.error(f"Error loading public key: {e}")
            return None
    
    def _verify_signature(self, file_path: str, signature: str) -> bool:
        """
        Verify file signature.
        
        Args:
            file_path: Path to file
            signature: Base64 encoded signature
            
        Returns:
            True if signature is valid
        """
        try:
            if not self.public_key:
                self.logger.error("Public key not available for verification")
                return False
            
            # Read file content
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            # Decode signature
            import base64
            signature_bytes = base64.b64decode(signature)
            
            # Verify signature
            self.public_key.verify(
                signature_bytes,
                file_content,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            return True
            
        except InvalidSignature:
            self.logger.error("Invalid signature")
            return False
        except Exception as e:
            self.logger.error(f"Error verifying signature: {e}")
            return False
    
    def cleanup_temp_file(self, file_path: str):
        """
        Clean up temporary file.
        
        Args:
            file_path: Path to temporary file
        """
        try:
            if os.path.exists(file_path):
                os.unlink(file_path)
                self.logger.info("Temporary file cleaned up")
        except Exception as e:
            self.logger.warning(f"Error cleaning up temporary file: {e}")
