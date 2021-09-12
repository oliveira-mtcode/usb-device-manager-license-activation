"""
Tests for download manager functionality.
"""

import pytest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock, mock_open
from src.core.download_manager import DownloadManager
from src.core.config import Config


class TestDownloadManager:
    """Test cases for DownloadManager."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.config = Mock(spec=Config)
        self.config.download.base_url = "https://downloads.example.com"
        self.config.download.public_key_path = "keys/public.pem"
        self.config.download.timeout = 30
        
        self.download_manager = DownloadManager(self.config)
    
    @patch('src.core.download_manager.requests.Session.get')
    def test_download_package_success(self, mock_get):
        """Test successful package download."""
        # Mock successful download response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {'content-length': '1000'}
        mock_response.iter_content.return_value = [b'chunk1', b'chunk2', b'chunk3']
        mock_get.return_value = mock_response
        
        # Mock signature verification
        with patch.object(self.download_manager, '_verify_signature') as mock_verify:
            mock_verify.return_value = True
            
            success, file_path = self.download_manager.download_package(
                "https://example.com/package.zip", "test_signature"
            )
            
            assert success is True
            assert file_path is not None
            assert os.path.exists(file_path)
            
            # Cleanup
            if file_path and os.path.exists(file_path):
                os.unlink(file_path)
    
    @patch('src.core.download_manager.requests.Session.get')
    def test_download_package_network_error(self, mock_get):
        """Test package download with network error."""
        # Mock network error
        mock_get.side_effect = Exception("Network error")
        
        success, file_path = self.download_manager.download_package(
            "https://example.com/package.zip", "test_signature"
        )
        
        assert success is False
        assert file_path is None
    
    @patch('src.core.download_manager.requests.Session.get')
    def test_download_package_signature_verification_failed(self, mock_get):
        """Test package download with signature verification failure."""
        # Mock successful download response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.headers = {'content-length': '1000'}
        mock_response.iter_content.return_value = [b'chunk1', b'chunk2', b'chunk3']
        mock_get.return_value = mock_response
        
        # Mock signature verification failure
        with patch.object(self.download_manager, '_verify_signature') as mock_verify:
            mock_verify.return_value = False
            
            success, file_path = self.download_manager.download_package(
                "https://example.com/package.zip", "invalid_signature"
            )
            
            assert success is False
            assert file_path is None
    
    @patch('src.core.download_manager.requests.Session.get')
    def test_get_package_info_success(self, mock_get):
        """Test successful package info retrieval."""
        # Mock successful response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'id': 'test_package',
            'name': 'Test Package',
            'version': '1.0.0',
            'size': 1024
        }
        mock_get.return_value = mock_response
        
        package_info = self.download_manager.get_package_info("test_package")
        
        assert package_info is not None
        assert package_info['id'] == 'test_package'
        assert package_info['name'] == 'Test Package'
    
    @patch('src.core.download_manager.requests.Session.get')
    def test_get_package_info_failure(self, mock_get):
        """Test package info retrieval failure."""
        # Mock failed response
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        package_info = self.download_manager.get_package_info("nonexistent_package")
        
        assert package_info is None
    
    def test_install_package_to_device_success(self):
        """Test successful package installation."""
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_file.write(b"test package content")
            temp_path = temp_file.name
        
        try:
            success = self.download_manager.install_package_to_device(
                temp_path, "USB_1234_5678"
            )
            
            assert success is True
        finally:
            # Cleanup
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def test_install_package_to_device_file_not_found(self):
        """Test package installation with non-existent file."""
        success = self.download_manager.install_package_to_device(
            "nonexistent_file.zip", "USB_1234_5678"
        )
        
        assert success is False
    
    @patch('src.core.download_manager.os.path.exists')
    def test_load_public_key_success(self, mock_exists):
        """Test successful public key loading."""
        mock_exists.return_value = True
        
        # Mock public key file
        with patch('builtins.open', mock_open(read_data=b"-----BEGIN PUBLIC KEY-----\ntest_key\n-----END PUBLIC KEY-----")):
            with patch('src.core.download_manager.serialization.load_pem_public_key') as mock_load:
                mock_key = Mock()
                mock_load.return_value = mock_key
                
                public_key = self.download_manager._load_public_key()
                
                assert public_key is not None
    
    @patch('src.core.download_manager.os.path.exists')
    def test_load_public_key_file_not_found(self, mock_exists):
        """Test public key loading when file doesn't exist."""
        mock_exists.return_value = False
        
        public_key = self.download_manager._load_public_key()
        
        assert public_key is None
    
    def test_verify_signature_no_public_key(self):
        """Test signature verification without public key."""
        self.download_manager.public_key = None
        
        result = self.download_manager._verify_signature("test_file", "test_signature")
        
        assert result is False
    
    def test_cleanup_temp_file_success(self):
        """Test successful temporary file cleanup."""
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False) as temp_file:
            temp_path = temp_file.name
        
        # Test cleanup
        self.download_manager.cleanup_temp_file(temp_path)
        
        # File should be deleted
        assert not os.path.exists(temp_path)
    
    def test_cleanup_temp_file_not_found(self):
        """Test cleanup of non-existent file."""
        # Should not raise exception
        self.download_manager.cleanup_temp_file("nonexistent_file")
    
    def test_cleanup_temp_file_permission_error(self):
        """Test cleanup with permission error."""
        # Mock permission error
        with patch('src.core.download_manager.os.unlink') as mock_unlink:
            mock_unlink.side_effect = PermissionError("Permission denied")
            
            # Should not raise exception
            self.download_manager.cleanup_temp_file("test_file")


