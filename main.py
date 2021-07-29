#!/usr/bin/env python3
"""
USB Device Manager with License Activation
Main application entry point.
"""

import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from src.gui.main_window import MainWindow
from src.core.config import Config
from src.core.logger import setup_logger

def main():
    """Main application entry point."""
    # Enable high DPI scaling
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    app.setApplicationName("USB Device Manager")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("USB Device Manager")
    
    # Setup logging
    logger = setup_logger()
    logger.info("Starting USB Device Manager application")
    
    # Initialize configuration
    config = Config()
    
    # Create and show main window
    window = MainWindow(config)
    window.show()
    
    # Start event loop
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
