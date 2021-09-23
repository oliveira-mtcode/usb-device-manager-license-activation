"""
Main application window for USB Device Manager.
"""

import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTextEdit, QProgressBar,
    QGroupBox, QGridLayout, QMessageBox, QTabWidget,
    QStatusBar, QMenuBar, QMenu, QFileDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QFont, QIcon, QAction

from ..core.config import Config
from ..core.license_manager import LicenseManager
from ..core.usb_manager import USBManager, USBDevice
from ..core.download_manager import DownloadManager
from ..core.logger import setup_logger


class LicenseVerificationThread(QThread):
    """Thread for license verification."""
    
    verification_complete = pyqtSignal(bool, str, dict)
    
    def __init__(self, license_manager, license_key):
        super().__init__()
        self.license_manager = license_manager
        self.license_key = license_key
    
    def run(self):
        """Run license verification."""
        success, license_data = self.license_manager.verify_license_key(self.license_key)
        if success:
            self.verification_complete.emit(True, "License verified successfully", license_data)
        else:
            self.verification_complete.emit(False, "License verification failed", {})


class USBDetectionThread(QThread):
    """Thread for USB device detection."""
    
    device_found = pyqtSignal(object)
    detection_complete = pyqtSignal(list)
    
    def __init__(self, usb_manager):
        super().__init__()
        self.usb_manager = usb_manager
    
    def run(self):
        """Run USB device detection."""
        devices = self.usb_manager.detect_usb_devices()
        self.detection_complete.emit(devices)
        
        # Check for target device
        target_device = self.usb_manager.find_target_device()
        if target_device:
            self.device_found.emit(target_device)


class DownloadThread(QThread):
    """Thread for package download."""
    
    download_progress = pyqtSignal(int)
    download_complete = pyqtSignal(bool, str)
    
    def __init__(self, download_manager, package_url, signature):
        super().__init__()
        self.download_manager = download_manager
        self.package_url = package_url
        self.signature = signature
    
    def run(self):
        """Run package download."""
        success, file_path = self.download_manager.download_package(
            self.package_url, self.signature
        )
        self.download_complete.emit(success, file_path or "")


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, config: Config):
        """
        Initialize main window.
        
        Args:
            config: Application configuration
        """
        super().__init__()
        self.config = config
        self.logger = setup_logger(__name__)
        
        # Initialize managers
        self.license_manager = LicenseManager(config)
        self.usb_manager = USBManager(config)
        self.download_manager = DownloadManager(config)
        
        # Current state
        self.current_license = None
        self.current_device = None
        self.current_package = None
        
        # Setup UI
        self.setup_ui()
        self.setup_menu()
        self.setup_status_bar()
        
        # Start USB monitoring
        self.start_usb_monitoring()
    
    def setup_ui(self):
        """Setup user interface."""
        self.setWindowTitle("USB Device Manager with License Activation")
        self.setGeometry(100, 100, 1000, 700)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)
        
        # License tab
        self.setup_license_tab()
        
        # Device tab
        self.setup_device_tab()
        
        # Download tab
        self.setup_download_tab()
        
        # Status tab
        self.setup_status_tab()
    
    def setup_license_tab(self):
        """Setup license verification tab."""
        license_widget = QWidget()
        layout = QVBoxLayout(license_widget)
        
        # License key input
        key_group = QGroupBox("License Key")
        key_layout = QVBoxLayout(key_group)
        
        self.license_key_input = QLineEdit()
        self.license_key_input.setPlaceholderText("Enter your license key")
        key_layout.addWidget(QLabel("License Key:"))
        key_layout.addWidget(self.license_key_input)
        
        self.verify_button = QPushButton("Verify License")
        self.verify_button.clicked.connect(self.verify_license)
        key_layout.addWidget(self.verify_button)
        
        layout.addWidget(key_group)
        
        # License status
        status_group = QGroupBox("License Status")
        status_layout = QVBoxLayout(status_group)
        
        self.license_status_label = QLabel("No license verified")
        self.license_status_label.setStyleSheet("color: red; font-weight: bold;")
        status_layout.addWidget(self.license_status_label)
        
        self.license_details = QTextEdit()
        self.license_details.setReadOnly(True)
        self.license_details.setMaximumHeight(150)
        status_layout.addWidget(self.license_details)
        
        layout.addWidget(status_group)
        
        self.tab_widget.addTab(license_widget, "License")
    
    def setup_device_tab(self):
        """Setup device detection tab."""
        device_widget = QWidget()
        layout = QVBoxLayout(device_widget)
        
        # Device detection
        detection_group = QGroupBox("Device Detection")
        detection_layout = QVBoxLayout(detection_group)
        
        self.detect_button = QPushButton("Detect USB Devices")
        self.detect_button.clicked.connect(self.detect_devices)
        detection_layout.addWidget(self.detect_button)
        
        self.device_list = QTextEdit()
        self.device_list.setReadOnly(True)
        self.device_list.setMaximumHeight(200)
        detection_layout.addWidget(self.device_list)
        
        layout.addWidget(detection_group)
        
        # Target device configuration
        target_group = QGroupBox("Target Device Configuration")
        target_layout = QGridLayout(target_group)
        
        target_layout.addWidget(QLabel("Vendor ID:"), 0, 0)
        self.vendor_id_input = QLineEdit()
        self.vendor_id_input.setPlaceholderText("e.g., 1234")
        target_layout.addWidget(self.vendor_id_input, 0, 1)
        
        target_layout.addWidget(QLabel("Product ID:"), 1, 0)
        self.product_id_input = QLineEdit()
        self.product_id_input.setPlaceholderText("e.g., 5678")
        target_layout.addWidget(self.product_id_input, 1, 1)
        
        self.set_target_button = QPushButton("Set Target Device")
        self.set_target_button.clicked.connect(self.set_target_device)
        target_layout.addWidget(self.set_target_button, 2, 0, 1, 2)
        
        layout.addWidget(target_group)
        
        # Device status
        device_status_group = QGroupBox("Device Status")
        device_status_layout = QVBoxLayout(device_status_group)
        
        self.device_status_label = QLabel("No target device found")
        self.device_status_label.setStyleSheet("color: red; font-weight: bold;")
        device_status_layout.addWidget(self.device_status_label)
        
        self.device_fingerprint_label = QLabel("Device Fingerprint: Not available")
        device_status_layout.addWidget(self.device_fingerprint_label)
        
        layout.addWidget(device_status_group)
        
        self.tab_widget.addTab(device_widget, "Device")
    
    def setup_download_tab(self):
        """Setup download and installation tab."""
        download_widget = QWidget()
        layout = QVBoxLayout(download_widget)
        
        # Package download
        download_group = QGroupBox("Package Download")
        download_layout = QVBoxLayout(download_group)
        
        download_layout.addWidget(QLabel("Package URL:"))
        self.package_url_input = QLineEdit()
        self.package_url_input.setPlaceholderText("https://example.com/package.zip")
        download_layout.addWidget(self.package_url_input)
        
        download_layout.addWidget(QLabel("Signature:"))
        self.signature_input = QLineEdit()
        self.signature_input.setPlaceholderText("Base64 encoded signature")
        download_layout.addWidget(self.signature_input)
        
        self.download_button = QPushButton("Download Package")
        self.download_button.clicked.connect(self.download_package)
        download_layout.addWidget(self.download_button)
        
        self.download_progress = QProgressBar()
        download_layout.addWidget(self.download_progress)
        
        layout.addWidget(download_group)
        
        # Installation
        install_group = QGroupBox("Installation")
        install_layout = QVBoxLayout(install_group)
        
        self.install_button = QPushButton("Install to Device")
        self.install_button.clicked.connect(self.install_package)
        self.install_button.setEnabled(False)
        install_layout.addWidget(self.install_button)
        
        self.install_status = QLabel("No package downloaded")
        install_layout.addWidget(self.install_status)
        
        layout.addWidget(install_group)
        
        self.tab_widget.addTab(download_widget, "Download")
    
    def setup_status_tab(self):
        """Setup status and logs tab."""
        status_widget = QWidget()
        layout = QVBoxLayout(status_widget)
        
        # Application status
        app_status_group = QGroupBox("Application Status")
        app_status_layout = QVBoxLayout(app_status_group)
        
        self.app_status_text = QTextEdit()
        self.app_status_text.setReadOnly(True)
        app_status_layout.addWidget(self.app_status_text)
        
        layout.addWidget(app_status_group)
        
        # Logs
        logs_group = QGroupBox("Application Logs")
        logs_layout = QVBoxLayout(logs_group)
        
        self.logs_text = QTextEdit()
        self.logs_text.setReadOnly(True)
        logs_layout.addWidget(self.logs_text)
        
        layout.addWidget(logs_group)
        
        self.tab_widget.addTab(status_widget, "Status")
    
    def setup_menu(self):
        """Setup menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("File")
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Settings menu
        settings_menu = menubar.addMenu("Settings")
        
        config_action = QAction("Configuration", self)
        config_action.triggered.connect(self.show_configuration)
        settings_menu.addAction(config_action)
        
        # Help menu
        help_menu = menubar.addMenu("Help")
        
        about_action = QAction("About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def setup_status_bar(self):
        """Setup status bar."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
    
    def start_usb_monitoring(self):
        """Start USB device monitoring."""
        self.usb_timer = QTimer()
        self.usb_timer.timeout.connect(self.check_usb_devices)
        self.usb_timer.start(5000)  # Check every 5 seconds
    
    def verify_license(self):
        """Verify license key."""
        license_key = self.license_key_input.text().strip()
        if not license_key:
            QMessageBox.warning(self, "Warning", "Please enter a license key")
            return
        
        self.verify_button.setEnabled(False)
        self.license_status_label.setText("Verifying license...")
        self.license_status_label.setStyleSheet("color: orange; font-weight: bold;")
        
        # Start verification thread
        self.verification_thread = LicenseVerificationThread(
            self.license_manager, license_key
        )
        self.verification_thread.verification_complete.connect(self.on_license_verified)
        self.verification_thread.start()
    
    def on_license_verified(self, success: bool, message: str, license_data: dict):
        """Handle license verification result."""
        self.verify_button.setEnabled(True)
        
        if success:
            self.current_license = license_data
            self.license_status_label.setText("License verified successfully")
            self.license_status_label.setStyleSheet("color: green; font-weight: bold;")
            
            # Display license details
            details = f"License Key: {license_data.get('key', 'N/A')}\n"
            details += f"Status: {license_data.get('status', 'N/A')}\n"
            details += f"Expires: {license_data.get('expiresAt', 'N/A')}\n"
            details += f"Product: {license_data.get('productName', 'N/A')}"
            self.license_details.setText(details)
            
            self.status_bar.showMessage("License verified successfully")
        else:
            self.license_status_label.setText("License verification failed")
            self.license_status_label.setStyleSheet("color: red; font-weight: bold;")
            self.license_details.setText("")
            self.status_bar.showMessage("License verification failed")
    
    def detect_devices(self):
        """Detect USB devices."""
        self.detect_button.setEnabled(False)
        self.device_list.setText("Detecting devices...")
        
        # Start detection thread
        self.detection_thread = USBDetectionThread(self.usb_manager)
        self.detection_thread.detection_complete.connect(self.on_devices_detected)
        self.detection_thread.device_found.connect(self.on_target_device_found)
        self.detection_thread.start()
    
    def on_devices_detected(self, devices: list):
        """Handle device detection result."""
        self.detect_button.setEnabled(True)
        
        if devices:
            device_text = f"Found {len(devices)} USB devices:\n\n"
            for device in devices:
                device_text += f"VID: {device.vendor_id:04X}, PID: {device.product_id:04X}\n"
                device_text += f"Manufacturer: {device.manufacturer}\n"
                device_text += f"Product: {device.product}\n"
                device_text += f"Serial: {device.serial_number}\n\n"
            
            self.device_list.setText(device_text)
            self.status_bar.showMessage(f"Found {len(devices)} USB devices")
        else:
            self.device_list.setText("No USB devices found")
            self.status_bar.showMessage("No USB devices found")
    
    def on_target_device_found(self, device: USBDevice):
        """Handle target device found."""
        self.current_device = device
        self.device_status_label.setText("Target device found")
        self.device_status_label.setStyleSheet("color: green; font-weight: bold;")
        self.device_fingerprint_label.setText(f"Device Fingerprint: {device.fingerprint[:16]}...")
        self.status_bar.showMessage("Target device found")
    
    def set_target_device(self):
        """Set target device configuration."""
        try:
            vendor_id = int(self.vendor_id_input.text(), 16)
            product_id = int(self.product_id_input.text(), 16)
            
            self.usb_manager.set_target_device(vendor_id, product_id)
            QMessageBox.information(self, "Success", "Target device configuration updated")
            
        except ValueError:
            QMessageBox.warning(self, "Error", "Invalid vendor or product ID format")
    
    def download_package(self):
        """Download package."""
        package_url = self.package_url_input.text().strip()
        signature = self.signature_input.text().strip()
        
        if not package_url or not signature:
            QMessageBox.warning(self, "Warning", "Please enter package URL and signature")
            return
        
        self.download_button.setEnabled(False)
        self.download_progress.setValue(0)
        
        # Start download thread
        self.download_thread = DownloadThread(
            self.download_manager, package_url, signature
        )
        self.download_thread.download_complete.connect(self.on_download_complete)
        self.download_thread.start()
    
    def on_download_complete(self, success: bool, file_path: str):
        """Handle download completion."""
        self.download_button.setEnabled(True)
        
        if success:
            self.current_package = file_path
            self.install_button.setEnabled(True)
            self.install_status.setText(f"Package downloaded: {file_path}")
            self.status_bar.showMessage("Package downloaded successfully")
        else:
            self.install_status.setText("Download failed")
            self.status_bar.showMessage("Download failed")
    
    def install_package(self):
        """Install package to device."""
        if not self.current_package or not self.current_device:
            QMessageBox.warning(self, "Warning", "No package or device available")
            return
        
        success = self.download_manager.install_package_to_device(
            self.current_package, self.current_device.device_path
        )
        
        if success:
            self.install_status.setText("Package installed successfully")
            self.status_bar.showMessage("Package installed successfully")
        else:
            self.install_status.setText("Installation failed")
            self.status_bar.showMessage("Installation failed")
    
    def check_usb_devices(self):
        """Check USB devices periodically."""
        if self.current_device:
            if not self.usb_manager.is_device_accessible(self.current_device):
                self.device_status_label.setText("Target device disconnected")
                self.device_status_label.setStyleSheet("color: red; font-weight: bold;")
                self.status_bar.showMessage("Target device disconnected")
    
    def show_configuration(self):
        """Show configuration dialog."""
        QMessageBox.information(self, "Configuration", "Configuration dialog not implemented yet")
    
    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(self, "About", 
                         "USB Device Manager with License Activation\n"
                         "Version 1.0.0\n\n"
                         "A cross-platform Python GUI application for managing "
                         "USB devices with secure licensing.")


