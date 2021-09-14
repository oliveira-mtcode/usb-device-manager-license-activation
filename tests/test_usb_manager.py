"""
Tests for USB manager functionality.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.core.usb_manager import USBManager, USBDevice


class TestUSBManager:
    """Test cases for USBManager."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.usb_manager = USBManager()
    
    def test_set_target_device(self):
        """Test setting target device."""
        vendor_id = 0x1234
        product_id = 0x5678
        
        self.usb_manager.set_target_device(vendor_id, product_id)
        
        assert self.usb_manager.target_vendor_id == vendor_id
        assert self.usb_manager.target_product_id == product_id
    
    @patch('src.core.usb_manager.usb.core.find')
    def test_detect_usb_devices(self, mock_find):
        """Test USB device detection."""
        # Mock USB devices
        mock_device1 = Mock()
        mock_device1.idVendor = 0x1234
        mock_device1.idProduct = 0x5678
        mock_device1.iManufacturer = 1
        mock_device1.iProduct = 2
        mock_device1.iSerialNumber = 3
        
        mock_device2 = Mock()
        mock_device2.idVendor = 0xABCD
        mock_device2.idProduct = 0xEFGH
        mock_device2.iManufacturer = 1
        mock_device2.iProduct = 2
        mock_device2.iSerialNumber = 3
        
        mock_find.return_value = [mock_device1, mock_device2]
        
        # Mock string descriptors
        with patch.object(self.usb_manager, '_get_string_descriptor') as mock_string:
            mock_string.return_value = "Test Manufacturer"
            
            with patch.object(self.usb_manager, '_get_device_path') as mock_path:
                mock_path.return_value = "USB_1234_5678"
                
                devices = self.usb_manager.detect_usb_devices()
                
                assert len(devices) == 2
                assert all(isinstance(device, USBDevice) for device in devices)
    
    @patch('src.core.usb_manager.usb.core.find')
    def test_find_target_device_found(self, mock_find):
        """Test finding target device when present."""
        # Set target device
        self.usb_manager.set_target_device(0x1234, 0x5678)
        
        # Mock target device
        mock_device = Mock()
        mock_device.idVendor = 0x1234
        mock_device.idProduct = 0x5678
        mock_device.iManufacturer = 1
        mock_device.iProduct = 2
        mock_device.iSerialNumber = 3
        
        mock_find.return_value = [mock_device]
        
        # Mock string descriptors
        with patch.object(self.usb_manager, '_get_string_descriptor') as mock_string:
            mock_string.return_value = "Test Manufacturer"
            
            with patch.object(self.usb_manager, '_get_device_path') as mock_path:
                mock_path.return_value = "USB_1234_5678"
                
                target_device = self.usb_manager.find_target_device()
                
                assert target_device is not None
                assert target_device.vendor_id == 0x1234
                assert target_device.product_id == 0x5678
    
    def test_find_target_device_not_found(self):
        """Test finding target device when not present."""
        # Set target device
        self.usb_manager.set_target_device(0x1234, 0x5678)
        
        # Mock no devices found
        with patch.object(self.usb_manager, 'detect_usb_devices') as mock_detect:
            mock_detect.return_value = []
            
            target_device = self.usb_manager.find_target_device()
            
            assert target_device is None
    
    def test_generate_device_fingerprint(self):
        """Test device fingerprint generation."""
        device = USBDevice(
            vendor_id=0x1234,
            product_id=0x5678,
            serial_number="TEST123",
            manufacturer="Test Manufacturer",
            product="Test Product",
            device_path="USB_1234_5678",
            fingerprint=""
        )
        
        # Mock system info
        with patch.object(self.usb_manager, '_get_system_info') as mock_sys_info:
            mock_sys_info.return_value = {
                'platform': 'Windows-10',
                'machine': 'x86_64'
            }
            
            fingerprint = self.usb_manager.generate_device_fingerprint(device)
            
            assert isinstance(fingerprint, str)
            assert len(fingerprint) == 64  # SHA256 hex length
    
    def test_generate_device_fingerprint_consistency(self):
        """Test that device fingerprint is consistent."""
        device = USBDevice(
            vendor_id=0x1234,
            product_id=0x5678,
            serial_number="TEST123",
            manufacturer="Test Manufacturer",
            product="Test Product",
            device_path="USB_1234_5678",
            fingerprint=""
        )
        
        # Mock system info
        with patch.object(self.usb_manager, '_get_system_info') as mock_sys_info:
            mock_sys_info.return_value = {
                'platform': 'Windows-10',
                'machine': 'x86_64'
            }
            
            fingerprint1 = self.usb_manager.generate_device_fingerprint(device)
            fingerprint2 = self.usb_manager.generate_device_fingerprint(device)
            
            assert fingerprint1 == fingerprint2
    
    @patch('src.core.usb_manager.usb.core.find')
    def test_is_device_accessible_true(self, mock_find):
        """Test device accessibility when device is present."""
        device = USBDevice(
            vendor_id=0x1234,
            product_id=0x5678,
            serial_number="TEST123",
            manufacturer="Test Manufacturer",
            product="Test Product",
            device_path="USB_1234_5678",
            fingerprint="test_fingerprint"
        )
        
        # Mock device found
        mock_device = Mock()
        mock_find.return_value = mock_device
        
        is_accessible = self.usb_manager.is_device_accessible(device)
        
        assert is_accessible is True
    
    @patch('src.core.usb_manager.usb.core.find')
    def test_is_device_accessible_false(self, mock_find):
        """Test device accessibility when device is not present."""
        device = USBDevice(
            vendor_id=0x1234,
            product_id=0x5678,
            serial_number="TEST123",
            manufacturer="Test Manufacturer",
            product="Test Product",
            device_path="USB_1234_5678",
            fingerprint="test_fingerprint"
        )
        
        # Mock device not found
        mock_find.return_value = None
        
        is_accessible = self.usb_manager.is_device_accessible(device)
        
        assert is_accessible is False
    
    def test_get_system_info(self):
        """Test system information gathering."""
        with patch('src.core.usb_manager.platform.platform') as mock_platform:
            with patch('src.core.usb_manager.platform.machine') as mock_machine:
                with patch('src.core.usb_manager.psutil.cpu_count') as mock_cpu:
                    with patch('src.core.usb_manager.psutil.virtual_memory') as mock_memory:
                        mock_platform.return_value = "Windows-10"
                        mock_machine.return_value = "x86_64"
                        mock_cpu.return_value = 4
                        mock_memory.return_value.total = 8589934592
                        
                        sys_info = self.usb_manager._get_system_info()
                        
                        assert 'platform' in sys_info
                        assert 'machine' in sys_info
                        assert 'cpu_count' in sys_info
                        assert 'memory_total' in sys_info


