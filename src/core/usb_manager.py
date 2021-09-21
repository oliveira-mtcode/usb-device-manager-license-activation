"""
USB device detection and fingerprinting.
"""

import usb.core
import usb.util
import hashlib
import platform
import psutil
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

from .logger import setup_logger


@dataclass
class USBDevice:
    """USB device information."""
    vendor_id: int
    product_id: int
    serial_number: str
    manufacturer: str
    product: str
    device_path: str
    fingerprint: str


class USBManager:
    """Manages USB device detection and fingerprinting."""
    
    def __init__(self):
        """Initialize USB manager."""
        self.logger = setup_logger(__name__)
        self.target_vendor_id = None  # Will be set based on configuration
        self.target_product_id = None
    
    def set_target_device(self, vendor_id: int, product_id: int):
        """
        Set target device to look for.
        
        Args:
            vendor_id: Target vendor ID
            product_id: Target product ID
        """
        self.target_vendor_id = vendor_id
        self.target_product_id = product_id
        self.logger.info(f"Target device set: VID={vendor_id:04x}, PID={product_id:04x}")
    
    def detect_usb_devices(self) -> List[USBDevice]:
        """
        Detect all USB devices.
        
        Returns:
            List of detected USB devices
        """
        devices = []
        
        try:
            # Find all USB devices
            usb_devices = usb.core.find(find_all=True)
            
            for device in usb_devices:
                try:
                    device_info = self._get_device_info(device)
                    if device_info:
                        devices.append(device_info)
                except Exception as e:
                    self.logger.warning(f"Error reading device info: {e}")
                    continue
            
            self.logger.info(f"Detected {len(devices)} USB devices")
            return devices
            
        except Exception as e:
            self.logger.error(f"Error detecting USB devices: {e}")
            return []
    
    def find_target_device(self) -> Optional[USBDevice]:
        """
        Find the target USB device.
        
        Returns:
            Target device if found, None otherwise
        """
        if not self.target_vendor_id or not self.target_product_id:
            self.logger.warning("Target device not configured")
            return None
        
        devices = self.detect_usb_devices()
        
        for device in devices:
            if (device.vendor_id == self.target_vendor_id and 
                device.product_id == self.target_product_id):
                self.logger.info(f"Target device found: {device.manufacturer} {device.product}")
                return device
        
        self.logger.warning("Target device not found")
        return None
    
    def generate_device_fingerprint(self, device: USBDevice) -> str:
        """
        Generate unique fingerprint for device.
        
        Args:
            device: USB device
            
        Returns:
            Device fingerprint string
        """
        # Collect various device attributes
        fingerprint_data = {
            'vendor_id': device.vendor_id,
            'product_id': device.product_id,
            'serial_number': device.serial_number,
            'manufacturer': device.manufacturer,
            'product': device.product,
            'device_path': device.device_path,
            'system_info': self._get_system_info()
        }
        
        # Create hash
        import json
        fingerprint_string = json.dumps(fingerprint_data, sort_keys=True)
        fingerprint = hashlib.sha256(fingerprint_string.encode()).hexdigest()
        
        self.logger.info(f"Generated fingerprint for device: {fingerprint[:16]}...")
        return fingerprint
    
    def _get_device_info(self, device) -> Optional[USBDevice]:
        """
        Extract device information from USB device.
        
        Args:
            device: USB device object
            
        Returns:
            USBDevice object or None if failed
        """
        try:
            # Get basic device descriptors
            vendor_id = device.idVendor
            product_id = device.idProduct
            
            # Try to get string descriptors
            manufacturer = self._get_string_descriptor(device, device.iManufacturer)
            product = self._get_string_descriptor(device, device.iProduct)
            serial_number = self._get_string_descriptor(device, device.iSerialNumber)
            
            # Get device path (platform-specific)
            device_path = self._get_device_path(device)
            
            # Create USBDevice object
            usb_device = USBDevice(
                vendor_id=vendor_id,
                product_id=product_id,
                serial_number=serial_number or "Unknown",
                manufacturer=manufacturer or "Unknown",
                product=product or "Unknown",
                device_path=device_path,
                fingerprint=""  # Will be generated separately
            )
            
            # Generate fingerprint
            usb_device.fingerprint = self.generate_device_fingerprint(usb_device)
            
            return usb_device
            
        except Exception as e:
            self.logger.warning(f"Error getting device info: {e}")
            return None
    
    def _get_string_descriptor(self, device, index: int) -> Optional[str]:
        """
        Get string descriptor from device.
        
        Args:
            device: USB device object
            index: String descriptor index
            
        Returns:
            String descriptor or None if failed
        """
        try:
            if index == 0:
                return None
            
            # Get string descriptor
            string_desc = usb.util.get_string(device, index)
            return string_desc
            
        except Exception as e:
            self.logger.debug(f"Error getting string descriptor {index}: {e}")
            return None
    
    def _get_device_path(self, device) -> str:
        """
        Get device path (platform-specific).
        
        Args:
            device: USB device object
            
        Returns:
            Device path string
        """
        try:
            if platform.system() == "Windows":
                # On Windows, use device bus and address
                return f"USB\\VID_{device.idVendor:04X}&PID_{device.idProduct:04X}"
            else:
                # On Linux/macOS, try to get more specific path
                return f"USB_{device.idVendor:04X}_{device.idProduct:04X}"
        except Exception:
            return "Unknown"
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get system information for fingerprinting."""
        try:
            return {
                'platform': platform.platform(),
                'machine': platform.machine(),
                'processor': platform.processor(),
                'cpu_count': psutil.cpu_count(),
                'memory_total': psutil.virtual_memory().total
            }
        except Exception as e:
            self.logger.warning(f"Error getting system info: {e}")
            return {}
    
    def is_device_accessible(self, device: USBDevice) -> bool:
        """
        Check if device is accessible for operations.
        
        Args:
            device: USB device
            
        Returns:
            True if device is accessible
        """
        try:
            # Try to find the device again to ensure it's still connected
            usb_device = usb.core.find(
                idVendor=device.vendor_id,
                idProduct=device.product_id
            )
            
            return usb_device is not None
            
        except Exception as e:
            self.logger.warning(f"Error checking device accessibility: {e}")
            return False


