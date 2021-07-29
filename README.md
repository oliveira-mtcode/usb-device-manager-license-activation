# USB Device Manager with License Activation

A robust, production-ready cross-platform Python GUI application for managing USB devices with secure licensing, hardware fingerprinting, and digital signature verification.

## 🚀 Features

- **Secure License Management**: Integration with Cryptlex API for license verification and management
- **Hardware Fingerprinting**: Unique device identification using USB device attributes and system information
- **Digital Signature Verification**: Secure package downloads with cryptographic signature verification
- **Cross-Platform Support**: Works on Windows, macOS, and Linux
- **Modern GUI**: User-friendly PyQt6 interface with real-time progress tracking
- **Encrypted Local Storage**: Secure local license caching with device-specific encryption
- **Runtime License Checking**: Continuous license validation during application use
- **Comprehensive Error Handling**: Robust error handling with clear user feedback

## 📋 Requirements

- Python 3.8 or higher
- USB device with proper drivers installed
- Internet connection for license verification and package downloads
- Administrator/root privileges for USB device access (on some systems)

## 🛠️ Installation

### Option 1: Using pip (Recommended)

```bash
# Clone the repository
git clone https://github.com/oliveira-mtcode/usb-device-manager-license-activation.git
cd usb-device-manager

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

### Option 2: Development Installation

```bash
# Clone the repository
git clone https://github.com/oliveira-mtcode/usb-device-manager-license-activation.git
cd usb-device-manager

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install in development mode
pip install -e .

# Run the application
python main.py
```

## 🔧 Configuration

### Cryptlex API Setup

1. Create a Cryptlex account at [https://cryptlex.com](https://cryptlex.com)
2. Create a new product and obtain your API key
3. Configure the application with your API credentials:

```python
# The application will prompt for configuration on first run
# Or you can manually edit the config file at ~/.usb_device_manager/config.json
```

### Target Device Configuration

1. Connect your target USB device
2. Use the Device tab to detect USB devices
3. Note the Vendor ID (VID) and Product ID (PID) of your target device
4. Configure the target device in the application

### Download Server Setup

1. Set up a secure download server with your packages
2. Generate RSA key pairs for digital signatures
3. Configure the download server URL and public key path

## 🎯 Usage

### 1. License Verification

1. **Purchase License**: Buy a license key from your e-commerce platform (e.g., Paddle)
2. **Enter License Key**: Input the license key in the License tab
3. **Verify License**: Click "Verify License" to validate with Cryptlex API
4. **View License Details**: Check license status, expiration, and product information

### 2. Device Detection and Fingerprinting

1. **Connect USB Device**: Plug in your target USB device
2. **Detect Devices**: Click "Detect USB Devices" to scan for connected devices
3. **Configure Target**: Set the Vendor ID and Product ID of your target device
4. **Generate Fingerprint**: The application automatically creates a unique device fingerprint
5. **Bind License**: The license is automatically bound to the device fingerprint

### 3. Package Download and Installation

1. **Enter Package URL**: Provide the URL of the software/firmware package
2. **Provide Signature**: Enter the digital signature for the package
3. **Download Package**: Click "Download Package" to securely download and verify
4. **Install to Device**: Click "Install to Device" to install the package

### 4. Runtime License Checking

- The application continuously monitors license validity
- Automatic license checks before device operations
- Clear status indicators for license and device states

## 🔒 Security Features

### License Security
- **Cryptlex Integration**: Industry-standard license management
- **Device Binding**: Licenses are bound to specific device fingerprints
- **Encrypted Storage**: Local license data is encrypted using device-specific keys
- **Expiration Checking**: Automatic license expiration validation

### Download Security
- **Digital Signatures**: All packages are cryptographically signed
- **Signature Verification**: Automatic verification of package integrity
- **Secure Transport**: HTTPS downloads with certificate validation
- **Tamper Detection**: Detection of modified or corrupted packages

### Device Security
- **Hardware Fingerprinting**: Unique device identification using multiple attributes
- **System Binding**: Device fingerprints include system-specific information
- **Access Control**: Runtime checks for device accessibility
- **Tamper Resistance**: Fingerprint changes indicate device modification

## 🏗️ Architecture

### Core Components

```
src/
├── core/                    # Core business logic
│   ├── config.py           # Configuration management
│   ├── license_manager.py  # License verification and storage
│   ├── usb_manager.py      # USB device detection and fingerprinting
│   ├── download_manager.py # Secure download and verification
│   └── logger.py           # Logging configuration
├── gui/                     # User interface components
│   └── main_window.py      # Main application window
└── tests/                   # Test modules
    ├── test_license_manager.py
    ├── test_usb_manager.py
    └── test_download_manager.py
```

### Key Classes

- **`LicenseManager`**: Handles license verification, storage, and validation
- **`USBManager`**: Manages USB device detection and fingerprinting
- **`DownloadManager`**: Handles secure downloads and signature verification
- **`MainWindow`**: Main GUI application with tabbed interface

## 🔄 Workflow

```mermaid
graph TD
    A[User Purchases License] --> B[Receive License Key]
    B --> C[Enter License Key in GUI]
    C --> D[Verify with Cryptlex API]
    D --> E{License Valid?}
    E -->|No| F[Show Error Message]
    E -->|Yes| G[Connect USB Device]
    G --> H[Detect and Fingerprint Device]
    H --> I[Bind License to Device]
    I --> J[Download Software Package]
    J --> K[Verify Digital Signature]
    K --> L{Signature Valid?}
    L -->|No| M[Show Security Error]
    L -->|Yes| N[Install to USB Device]
    N --> O[Save License Locally]
    O --> P[Runtime License Monitoring]
    P --> Q[Application Ready]
```

## 🧪 Testing

Run the test suite to verify functionality:

```bash
# Run all tests
pytest

# Run specific test modules
pytest tests/test_license_manager.py
pytest tests/test_usb_manager.py
pytest tests/test_download_manager.py

# Run with coverage
pytest --cov=src tests/
```

## 📝 Logging

The application provides comprehensive logging:

- **Log Location**: `~/.usb_device_manager/logs/`
- **Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Log Rotation**: Daily log files with automatic rotation
- **Log Content**: Detailed operation logs, error tracking, and performance metrics

## 🚨 Error Handling

The application includes robust error handling for:

- **Network Issues**: Automatic retry with exponential backoff
- **Invalid License Keys**: Clear error messages with resolution steps
- **Device Not Found**: Helpful guidance for device connection
- **Download Failures**: Retry mechanisms and fallback options
- **Signature Verification**: Security alerts for tampered packages
- **Permission Issues**: Clear instructions for privilege escalation

## 🔧 Troubleshooting

### Common Issues

1. **USB Device Not Detected**
   - Ensure device drivers are installed
   - Check USB connection and cable
   - Verify device is powered on
   - Try different USB port

2. **License Verification Failed**
   - Check internet connection
   - Verify license key is correct
   - Ensure Cryptlex API credentials are configured
   - Check license expiration date

3. **Download Failures**
   - Verify download URL is accessible
   - Check digital signature is correct
   - Ensure public key is properly configured
   - Check firewall and proxy settings

4. **Permission Errors**
   - Run application as administrator/root
   - Check USB device permissions
   - Verify file system permissions

### Debug Mode

Enable debug logging for detailed troubleshooting:

```python
# In the application configuration
logging_level = "DEBUG"
```

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Setup

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [https://docs.usbdevicemanager.com](https://docs.usbdevicemanager.com)
- **Issues**: [GitHub Issues](https://github.com/oliveira-mtcode/usb-device-manager-license-activation/issues)
- **Discussions**: [GitHub Discussions](https://github.com/oliveira-mtcode/usb-device-manager-license-activation/discussions)
- **Email**: support@usbdevicemanager.com

## 🗺️ Roadmap

- [ ] Multi-language support
- [ ] Advanced device management features
- [ ] Cloud-based license synchronization
- [ ] Mobile companion app
- [ ] API for third-party integrations
- [ ] Advanced analytics and reporting

## 🙏 Acknowledgments

- **Cryptlex**: For providing the license management platform
- **PyQt6**: For the excellent GUI framework
- **PyUSB**: For USB device access capabilities
- **Cryptography**: For secure cryptographic operations
- **Python Community**: For the amazing ecosystem and tools

---

**USB Device Manager with License Activation** - Secure, reliable, and user-friendly USB device management with enterprise-grade licensing.
