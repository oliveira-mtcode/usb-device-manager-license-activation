# Contributing to USB Device Manager

Thank you for your interest in contributing to USB Device Manager! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- Basic understanding of Python, PyQt6, and USB device management

### Development Setup

1. **Fork the Repository**
   ```bash
   # Fork on GitHub, then clone your fork
   git clone https://github.com/YOUR_USERNAME/usb-device-manager.git
   cd usb-device-manager
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -e .[dev]  # Install development dependencies
   ```

4. **Run Setup Script**
   ```bash
   python scripts/setup_environment.py
   ```

## 🛠️ Development Guidelines

### Code Style

- Follow PEP 8 style guidelines
- Use type hints for all functions and methods
- Write comprehensive docstrings for all classes and methods
- Keep functions small and focused on a single responsibility

### Testing

- Write tests for all new functionality
- Maintain at least 80% test coverage
- Use descriptive test names that explain the expected behavior
- Test both success and failure scenarios

### Documentation

- Update docstrings when adding new features
- Update README.md if adding new user-facing features
- Add comments for complex logic
- Update type hints when changing function signatures

## 📝 Pull Request Process

### Before Submitting

1. **Create a Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make Your Changes**
   - Write your code following the style guidelines
   - Add tests for new functionality
   - Update documentation as needed

3. **Run Tests**
   ```bash
   pytest
   pytest --cov=src tests/  # Run with coverage
   ```

4. **Check Code Quality**
   ```bash
   flake8 src/ tests/
   black src/ tests/
   mypy src/
   ```

5. **Commit Your Changes**
   ```bash
   git add .
   git commit -m "Add feature: brief description"
   ```

### Submitting a Pull Request

1. **Push Your Branch**
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Create Pull Request**
   - Go to the GitHub repository
   - Click "New Pull Request"
   - Select your branch
   - Fill out the pull request template

3. **Pull Request Template**
   ```markdown
   ## Description
   Brief description of changes

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update

   ## Testing
   - [ ] Tests pass locally
   - [ ] New tests added for new functionality
   - [ ] Manual testing completed

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Self-review completed
   - [ ] Documentation updated
   - [ ] No breaking changes (or clearly documented)
   ```

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Environment Information**
   - Operating System and version
   - Python version
   - Application version
   - USB device information (if relevant)

2. **Steps to Reproduce**
   - Clear, numbered steps
   - Expected behavior
   - Actual behavior

3. **Additional Context**
   - Error messages or logs
   - Screenshots (if applicable)
   - Related issues or discussions

## 💡 Feature Requests

When requesting features, please include:

1. **Problem Description**
   - What problem does this solve?
   - Why is this feature needed?

2. **Proposed Solution**
   - How should this feature work?
   - Any specific requirements or constraints?

3. **Alternatives Considered**
   - What other approaches were considered?
   - Why is this approach preferred?

## 🧪 Testing Guidelines

### Unit Tests

- Test individual functions and methods
- Mock external dependencies (APIs, file system, etc.)
- Test both success and failure paths
- Use descriptive test names

### Integration Tests

- Test component interactions
- Test with real USB devices (when possible)
- Test error handling and edge cases

### Manual Testing

- Test on different operating systems
- Test with various USB devices
- Test network connectivity scenarios
- Test license verification flows

## 📚 Code Documentation

### Docstring Format

```python
def example_function(param1: str, param2: int) -> bool:
    """
    Brief description of what the function does.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When param1 is invalid
        RuntimeError: When operation fails
    """
```

### Type Hints

```python
from typing import List, Dict, Optional, Tuple

def process_devices(devices: List[USBDevice]) -> Tuple[bool, Optional[str]]:
    """Process a list of USB devices."""
    pass
```

## 🔒 Security Considerations

When contributing code that handles:

- **License Data**: Ensure proper encryption and secure storage
- **USB Devices**: Validate device access and handle errors gracefully
- **Network Operations**: Use secure protocols and validate certificates
- **File Operations**: Validate file paths and handle permissions

## 🚀 Release Process

### Version Numbering

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Incompatible API changes
- **MINOR**: New functionality in a backwards compatible manner
- **PATCH**: Backwards compatible bug fixes

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version number updated
- [ ] Changelog updated
- [ ] Release notes prepared

## 🤝 Community Guidelines

### Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Follow the golden rule

### Communication

- Use clear, descriptive commit messages
- Be specific in pull request descriptions
- Ask questions when unsure
- Share knowledge and best practices

## 📞 Getting Help

- **GitHub Issues**: For bug reports and feature requests
- **GitHub Discussions**: For questions and general discussion
- **Email**: support@usbdevicemanager.com
- **Documentation**: Check the README.md and inline documentation

## 🙏 Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes
- Project documentation
- GitHub contributor list

Thank you for contributing to USB Device Manager! 🎉
