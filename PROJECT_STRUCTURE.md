# USB Device Manager - Project Structure

This document provides a comprehensive overview of the project structure and organization.

## 📁 Directory Structure

```
usb-device-manager-license-activation/
├── src/                          # Source code
│   ├── __init__.py              # Package initialization
│   ├── core/                    # Core business logic
│   │   ├── __init__.py
│   │   ├── config.py            # Configuration management
│   │   ├── license_manager.py   # License verification & storage
│   │   ├── usb_manager.py       # USB device detection & fingerprinting
│   │   ├── download_manager.py  # Secure download & signature verification
│   │   └── logger.py            # Logging configuration
│   └── gui/                     # User interface components
│       ├── __init__.py
│       └── main_window.py       # Main application window
├── tests/                       # Test modules
│   ├── __init__.py
│   ├── test_license_manager.py  # License manager tests
│   ├── test_usb_manager.py      # USB manager tests
│   └── test_download_manager.py # Download manager tests
├── scripts/                     # Utility scripts
│   ├── generate_keys.py         # RSA key pair generation
│   ├── sign_package.py         # Package signing utility
│   └── setup_environment.py    # Environment setup script
├── main.py                      # Application entry point
├── setup.py                     # Package setup configuration
├── requirements.txt             # Python dependencies
├── README.md                    # Project documentation
├── CONTRIBUTING.md              # Contribution guidelines
├── LICENSE                      # MIT License
├── .gitignore                  # Git ignore rules
└── PROJECT_STRUCTURE.md        # This file
```

## 🏗️ Architecture Overview

### Core Components

#### 1. Configuration Management (`src/core/config.py`)
- **Purpose**: Centralized configuration management
- **Features**:
  - Cryptlex API configuration
  - Download server settings
  - Security parameters
  - JSON-based configuration storage
- **Key Classes**:
  - `Config`: Main configuration manager
  - `CryptlexConfig`: Cryptlex API settings
  - `DownloadConfig`: Download server settings
  - `SecurityConfig`: Security-related settings

#### 2. License Management (`src/core/license_manager.py`)
- **Purpose**: License verification and secure storage
- **Features**:
  - Cryptlex API integration
  - License key verification
  - Encrypted local storage
  - Device binding
  - Expiration checking
- **Key Methods**:
  - `verify_license_key()`: Verify license with Cryptlex
  - `save_license_locally()`: Encrypt and store license
  - `load_license_for_device()`: Retrieve device-specific license
  - `is_license_valid()`: Check license validity

#### 3. USB Device Management (`src/core/usb_manager.py`)
- **Purpose**: USB device detection and fingerprinting
- **Features**:
  - USB device enumeration
  - Hardware fingerprinting
  - Device accessibility checking
  - System information collection
- **Key Classes**:
  - `USBManager`: Main USB management class
  - `USBDevice`: Device information dataclass
- **Key Methods**:
  - `detect_usb_devices()`: Scan for USB devices
  - `find_target_device()`: Locate specific device
  - `generate_device_fingerprint()`: Create unique device ID
  - `is_device_accessible()`: Check device availability

#### 4. Download Management (`src/core/download_manager.py`)
- **Purpose**: Secure package downloads and verification
- **Features**:
  - HTTPS downloads with progress tracking
  - Digital signature verification
  - Package installation to USB devices
  - RSA signature validation
- **Key Methods**:
  - `download_package()`: Secure download with verification
  - `get_package_info()`: Retrieve package metadata
  - `install_package_to_device()`: Install to USB device
  - `_verify_signature()`: Cryptographic signature verification

#### 5. GUI Components (`src/gui/main_window.py`)
- **Purpose**: User interface and interaction
- **Features**:
  - Tabbed interface for different functions
  - Real-time progress tracking
  - Error handling and user feedback
  - Threaded operations for responsiveness
- **Key Components**:
  - `MainWindow`: Main application window
  - `LicenseVerificationThread`: Background license verification
  - `USBDetectionThread`: Background device detection
  - `DownloadThread`: Background package downloads

### Test Structure

#### Test Organization
- **Unit Tests**: Individual component testing
- **Integration Tests**: Component interaction testing
- **Mock Testing**: External dependency simulation
- **Coverage**: Comprehensive test coverage

#### Test Files
- `test_license_manager.py`: License management tests
- `test_usb_manager.py`: USB device management tests
- `test_download_manager.py`: Download management tests

### Utility Scripts

#### Key Generation (`scripts/generate_keys.py`)
- Generates RSA key pairs for digital signatures
- Creates public/private key files
- Security best practices implementation

#### Package Signing (`scripts/sign_package.py`)
- Signs packages with digital signatures
- Command-line interface
- Base64 signature encoding

#### Environment Setup (`scripts/setup_environment.py`)
- Automated environment configuration
- Dependency installation
- Directory structure creation
- Sample configuration generation

## 🔄 Data Flow

### 1. License Verification Flow
```
User Input → License Key → Cryptlex API → Verification → Local Storage
```

### 2. Device Detection Flow
```
USB Scan → Device Enumeration → Fingerprinting → Target Matching
```

### 3. Download Flow
```
Package URL → Download → Signature Verification → Installation
```

### 4. Runtime Monitoring Flow
```
Continuous Monitoring → License Check → Device Check → Status Update
```

## 🛡️ Security Architecture

### Encryption Layers
1. **License Storage**: Device-specific encryption keys
2. **Digital Signatures**: RSA-based package verification
3. **Network Security**: HTTPS with certificate validation
4. **Local Storage**: Encrypted configuration and license data

### Security Features
- **Hardware Binding**: Device-specific license binding
- **Signature Verification**: Cryptographic package integrity
- **Secure Storage**: Encrypted local data
- **Access Control**: Runtime permission checking

## 📊 Logging and Monitoring

### Log Levels
- **DEBUG**: Detailed operation information
- **INFO**: General application flow
- **WARNING**: Non-critical issues
- **ERROR**: Application errors
- **CRITICAL**: System-level failures

### Log Locations
- **Application Logs**: `~/.usb_device_manager/logs/`
- **Daily Rotation**: Automatic log file rotation
- **Structured Logging**: JSON-formatted log entries

## 🚀 Deployment Structure

### Development Environment
```
venv/                    # Virtual environment
src/                     # Source code
tests/                   # Test modules
scripts/                 # Utility scripts
keys/                    # RSA key pairs
data/                    # Application data
logs/                    # Log files
```

### Production Environment
```
/opt/usb-device-manager/ # Application directory
/var/log/usb-device-manager/ # Log directory
/etc/usb-device-manager/ # Configuration directory
/usr/local/bin/          # Executable scripts
```

## 🔧 Configuration Management

### Configuration Files
- **Main Config**: `~/.usb_device_manager/config.json`
- **License Cache**: `~/.usb_device_manager/data/licenses.json`
- **Log Configuration**: Built-in logging setup

### Environment Variables
- `USB_DEVICE_MANAGER_CONFIG`: Custom config path
- `USB_DEVICE_MANAGER_LOG_LEVEL`: Logging level
- `USB_DEVICE_MANAGER_DEBUG`: Debug mode flag

## 📈 Performance Considerations

### Threading Strategy
- **GUI Thread**: Main application thread
- **Worker Threads**: Background operations
- **Thread Safety**: Proper synchronization

### Memory Management
- **Resource Cleanup**: Automatic cleanup of temporary files
- **Memory Monitoring**: Process memory usage tracking
- **Garbage Collection**: Proper object lifecycle management

### Network Optimization
- **Connection Pooling**: Reusable HTTP connections
- **Timeout Handling**: Configurable timeouts
- **Retry Logic**: Exponential backoff for failures

## 🧪 Testing Strategy

### Test Types
1. **Unit Tests**: Individual component testing
2. **Integration Tests**: Component interaction testing
3. **End-to-End Tests**: Complete workflow testing
4. **Performance Tests**: Load and stress testing

### Test Data
- **Mock Devices**: Simulated USB devices
- **Test Licenses**: Development license keys
- **Sample Packages**: Test software packages
- **Test Signatures**: Valid and invalid signatures

## 📚 Documentation Structure

### User Documentation
- **README.md**: Main project documentation
- **Installation Guide**: Setup instructions
- **User Manual**: Application usage guide
- **Troubleshooting**: Common issues and solutions

### Developer Documentation
- **API Reference**: Code documentation
- **Architecture Guide**: System design overview
- **Contributing Guide**: Development guidelines
- **Testing Guide**: Test strategy and execution

This structure provides a solid foundation for a production-ready USB device management application with secure licensing capabilities.


