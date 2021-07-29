"""
Tests for license manager functionality.
"""

import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from src.core.license_manager import LicenseManager
from src.core.config import Config


class TestLicenseManager:
    """Test cases for LicenseManager."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.config = Mock(spec=Config)
        self.config.cryptlex.api_key = "test_api_key"
        self.config.cryptlex.base_url = "https://api.cryptlex.com/v3"
        self.config.cryptlex.product_id = "test_product_id"
        self.config.security.license_cache_path = "test_licenses.json"
        
        self.license_manager = LicenseManager(self.config)
    
    @patch('src.core.license_manager.requests.Session.post')
    def test_verify_license_key_success(self, mock_post):
        """Test successful license verification."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'key': 'test_license_key',
            'status': 'active',
            'expiresAt': '2024-12-31T23:59:59Z',
            'productName': 'Test Product'
        }
        mock_post.return_value = mock_response
        
        # Test verification
        success, license_data = self.license_manager.verify_license_key("test_license_key")
        
        assert success is True
        assert license_data['key'] == 'test_license_key'
        assert license_data['status'] == 'active'
    
    @patch('src.core.license_manager.requests.Session.post')
    def test_verify_license_key_failure(self, mock_post):
        """Test failed license verification."""
        # Mock failed response
        mock_response = Mock()
        mock_response.status_code = 400
        mock_post.return_value = mock_response
        
        # Test verification
        success, license_data = self.license_manager.verify_license_key("invalid_key")
        
        assert success is False
        assert license_data is None
    
    @patch('src.core.license_manager.requests.Session.post')
    def test_verify_license_key_network_error(self, mock_post):
        """Test license verification with network error."""
        # Mock network error
        mock_post.side_effect = Exception("Network error")
        
        # Test verification
        success, license_data = self.license_manager.verify_license_key("test_key")
        
        assert success is False
        assert license_data is None
    
    def test_is_license_valid_active(self):
        """Test license validity check for active license."""
        license_data = {
            'status': 'active',
            'expiresAt': '2024-12-31T23:59:59Z'
        }
        
        assert self.license_manager.is_license_valid(license_data) is True
    
    def test_is_license_valid_expired(self):
        """Test license validity check for expired license."""
        license_data = {
            'status': 'active',
            'expiresAt': '2020-01-01T00:00:00Z'
        }
        
        assert self.license_manager.is_license_valid(license_data) is False
    
    def test_is_license_valid_inactive(self):
        """Test license validity check for inactive license."""
        license_data = {
            'status': 'inactive',
            'expiresAt': '2024-12-31T23:59:59Z'
        }
        
        assert self.license_manager.is_license_valid(license_data) is False
    
    @patch('src.core.license_manager.os.path.exists')
    @patch('builtins.open', create=True)
    def test_save_license_locally(self, mock_open, mock_exists):
        """Test saving license locally."""
        mock_exists.return_value = True
        
        # Mock file operations
        mock_file = MagicMock()
        mock_open.return_value.__enter__.return_value = mock_file
        
        license_data = {
            'key': 'test_license_key',
            'status': 'active',
            'expiresAt': '2024-12-31T23:59:59Z'
        }
        device_fingerprint = "test_fingerprint"
        
        # Test saving
        self.license_manager.save_license_locally(license_data, device_fingerprint)
        
        # Verify file was opened for writing
        mock_open.assert_called_once()
    
    @patch('src.core.license_manager.os.path.exists')
    @patch('builtins.open', create=True)
    def test_load_license_for_device(self, mock_open, mock_exists):
        """Test loading license for device."""
        mock_exists.return_value = True
        
        # Mock license data
        mock_license_data = {
            'test_license_key': {
                'data': 'encrypted_data',
                'device_fingerprint': 'test_fingerprint',
                'saved_at': '2024-01-01T00:00:00Z'
            }
        }
        
        mock_file = MagicMock()
        mock_file.read.return_value = json.dumps(mock_license_data)
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock decryption
        with patch.object(self.license_manager, '_decrypt_license_data') as mock_decrypt:
            mock_decrypt.return_value = {'key': 'test_license_key'}
            
            result = self.license_manager.load_license_for_device('test_fingerprint')
            
            assert result is not None
            assert result['key'] == 'test_license_key'
