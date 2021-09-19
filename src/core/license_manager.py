"""
License management and verification using Cryptlex API.
"""

import requests
import json
import hashlib
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

from .config import Config
from .logger import setup_logger


class LicenseManager:
    """Manages license verification and storage."""
    
    def __init__(self, config: Config):
        """
        Initialize license manager.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.logger = setup_logger(__name__)
        self.session = requests.Session()
        self.session.headers.update({
            'Authorization': f'Bearer {config.cryptlex.api_key}',
            'Content-Type': 'application/json'
        })
    
    def verify_license_key(self, license_key: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """
        Verify license key with Cryptlex API.
        
        Args:
            license_key: License key to verify
            
        Returns:
            Tuple of (is_valid, license_data)
        """
        try:
            url = f"{self.config.cryptlex.base_url}/licenses/validate"
            payload = {
                "key": license_key,
                "productId": self.config.cryptlex.product_id
            }
            
            response = self.session.post(url, json=payload, timeout=30)
            
            if response.status_code == 200:
                license_data = response.json()
                self.logger.info(f"License key verified successfully: {license_key[:8]}...")
                return True, license_data
            else:
                self.logger.warning(f"License verification failed: {response.status_code}")
                return False, None
                
        except requests.RequestException as e:
            self.logger.error(f"Network error during license verification: {e}")
            return False, None
        except Exception as e:
            self.logger.error(f"Unexpected error during license verification: {e}")
            return False, None
    
    def get_license_details(self, license_key: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed license information.
        
        Args:
            license_key: License key
            
        Returns:
            License details or None if failed
        """
        try:
            url = f"{self.config.cryptlex.base_url}/licenses"
            params = {"key": license_key}
            
            response = self.session.get(url, params=params, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('licenses'):
                    return data['licenses'][0]
            
            return None
            
        except requests.RequestException as e:
            self.logger.error(f"Network error getting license details: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error getting license details: {e}")
            return None
    
    def save_license_locally(self, license_data: Dict[str, Any], device_fingerprint: str):
        """
        Save license data locally in encrypted form.
        
        Args:
            license_data: License information
            device_fingerprint: Device fingerprint for binding
        """
        try:
            # Create encrypted license data
            encrypted_data = self._encrypt_license_data(license_data, device_fingerprint)
            
            # Load existing licenses
            licenses = self._load_licenses()
            
            # Add new license
            license_key = license_data.get('key', '')
            licenses[license_key] = {
                'data': encrypted_data,
                'device_fingerprint': device_fingerprint,
                'saved_at': datetime.now().isoformat(),
                'expires_at': license_data.get('expiresAt')
            }
            
            # Save to file
            self._save_licenses(licenses)
            self.logger.info(f"License saved locally for device: {device_fingerprint[:8]}...")
            
        except Exception as e:
            self.logger.error(f"Error saving license locally: {e}")
    
    def load_license_for_device(self, device_fingerprint: str) -> Optional[Dict[str, Any]]:
        """
        Load license data for a specific device.
        
        Args:
            device_fingerprint: Device fingerprint
            
        Returns:
            Decrypted license data or None
        """
        try:
            licenses = self._load_licenses()
            
            for license_key, license_info in licenses.items():
                if license_info.get('device_fingerprint') == device_fingerprint:
                    return self._decrypt_license_data(license_info['data'], device_fingerprint)
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error loading license for device: {e}")
            return None
    
    def is_license_valid(self, license_data: Dict[str, Any]) -> bool:
        """
        Check if license is still valid.
        
        Args:
            license_data: License information
            
        Returns:
            True if license is valid
        """
        try:
            # Check expiration
            expires_at = license_data.get('expiresAt')
            if expires_at:
                expiry_date = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
                if datetime.now() >= expiry_date:
                    return False
            
            # Check status
            status = license_data.get('status', '').lower()
            return status in ['active', 'trial']
            
        except Exception as e:
            self.logger.error(f"Error checking license validity: {e}")
            return False
    
    def _encrypt_license_data(self, data: Dict[str, Any], device_fingerprint: str) -> str:
        """Encrypt license data using device fingerprint as key."""
        # Generate encryption key from device fingerprint
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'usb_device_manager_salt',
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(device_fingerprint.encode()))
        
        # Encrypt data
        fernet = Fernet(key)
        encrypted_data = fernet.encrypt(json.dumps(data).encode())
        
        return base64.b64encode(encrypted_data).decode()
    
    def _decrypt_license_data(self, encrypted_data: str, device_fingerprint: str) -> Dict[str, Any]:
        """Decrypt license data using device fingerprint as key."""
        # Generate decryption key from device fingerprint
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'usb_device_manager_salt',
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(device_fingerprint.encode()))
        
        # Decrypt data
        fernet = Fernet(key)
        decrypted_data = fernet.decrypt(base64.b64decode(encrypted_data))
        
        return json.loads(decrypted_data.decode())
    
    def _load_licenses(self) -> Dict[str, Any]:
        """Load licenses from local storage."""
        try:
            if os.path.exists(self.config.security.license_cache_path):
                with open(self.config.security.license_cache_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.error(f"Error loading licenses: {e}")
        
        return {}
    
    def _save_licenses(self, licenses: Dict[str, Any]):
        """Save licenses to local storage."""
        try:
            with open(self.config.security.license_cache_path, 'w') as f:
                json.dump(licenses, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving licenses: {e}")


