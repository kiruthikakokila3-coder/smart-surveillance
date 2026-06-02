#!/usr/bin/env python3
"""
Installation and Setup Script for Smart Intruder Alert System
Run this script to set up the application
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


class Installer:
    """Installation utility for Smart Intruder Alert System"""
    
    def __init__(self):
        self.os_type = platform.system()
        self.python_version = sys.version_info
        self.project_dir = Path(__file__).parent
        
    def print_header(self, text):
        """Print formatted header"""
        print("\n" + "=" * 60)
        print(f" {text}")
        print("=" * 60 + "\n")
    
    def print_success(self, text):
        """Print success message"""
        print(f"✓ {text}")
    
    def print_error(self, text):
        """Print error message"""
        print(f"✗ {text}")
    
    def print_info(self, text):
        """Print info message"""
        print(f"ℹ {text}")
    
    def check_python_version(self):
        """Check if Python version is compatible"""
        self.print_header("Checking Python Version")
        
        if self.python_version.major < 3 or (self.python_version.major == 3 and self.python_version.minor < 8):
            self.print_error(f"Python 3.8+ required. Found: {self.python_version.major}.{self.python_version.minor}")
            return False
        
        self.print_success(f"Python {self.python_version.major}.{self.python_version.minor} detected")
        return True
    
    def check_camera(self):
        """Check if camera is available"""
        self.print_header("Checking Camera Access")
        
        try:
            import cv2
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                self.print_success("Camera detected and accessible")
                cap.release()
                return True
            else:
                self.print_error("Camera not accessible")
                return False
        except Exception as e:
            self.print_error(f"Could not check camera: {e}")
            return False
    
    def install_dependencies(self):
        """Install required packages"""
        self.print_header("Installing Dependencies")
        
        try:
            # Upgrade pip
            self.print_info("Upgrading pip...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
            self.print_success("pip upgraded")
            
            # Install requirements
            requirements_file = self.project_dir / "requirements.txt"
            if requirements_file.exists():
                self.print_info("Installing packages from requirements.txt...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)])
                self.print_success("All packages installed")
                return True
            else:
                self.print_error("requirements.txt not found")
                return False
                
        except Exception as e:
            self.print_error(f"Failed to install dependencies: {e}")
            return False
    
    def install_optional_features(self):
        """Offer to install optional features"""
        self.print_header("Optional Features")
        
        features = {
            'face_recognition': 'Advanced face recognition capabilities',
            'requests': 'Telegram and HTTP notifications',
            'sqlite3': 'Database event logging',
        }
        
        for package, description in features.items():
            response = input(f"Install {package} ({description})? [y/n]: ").lower()
            if response == 'y':
                try:
                    self.print_info(f"Installing {package}...")
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package])
                    self.print_success(f"{package} installed")
                except Exception as e:
                    self.print_error(f"Failed to install {package}: {e}")
    
    def create_directories(self):
        """Create necessary directories"""
        self.print_header("Creating Directories")
        
        directories = [
            'captures',
            'logs',
            'assets',
            'known_faces'
        ]
        
        for directory in directories:
            dir_path = self.project_dir / directory
            dir_path.mkdir(exist_ok=True)
            self.print_success(f"Created/verified: {directory}/")
    
    def create_config_files(self):
        """Create default configuration files"""
        self.print_header("Creating Configuration Files")
        
        # Create settings.json if it doesn't exist
        settings_file = self.project_dir / "settings.json"
        if not settings_file.exists():
            import json
            default_settings = {
                "motion_enabled": True,
                "face_detection_enabled": True,
                "night_mode_enabled": True,
                "alarm_enabled": True,
                "auto_screenshot": True,
                "telegram_enabled": False,
                "sensitivity": 7,
                "alarm_volume": 0.8,
                "alarm_duration": 3
            }
            
            try:
                with open(settings_file, 'w') as f:
                    json.dump(default_settings, f, indent=4)
                self.print_success("Created settings.json")
            except Exception as e:
                self.print_error(f"Failed to create settings.json: {e}")
        else:
            self.print_success("settings.json already exists")
    
    def create_shortcuts(self):
        """Create desktop shortcuts (Windows only)"""
        if self.os_type != "Windows":
            return
        
        self.print_header("Creating Desktop Shortcuts")
        
        try:
            import os
            desktop = Path.home() / "Desktop"
            
            # Create batch file
            batch_file = desktop / "Smart Intruder Alert.bat"
            if not batch_file.exists():
                batch_content = f'@echo off\ncd /d "{self.project_dir}"\npython main.py\npause'
                with open(batch_file, 'w') as f:
                    f.write(batch_content)
                self.print_success(f"Created desktop shortcut: {batch_file}")
            else:
                self.print_success("Desktop shortcut already exists")
                
        except Exception as e:
            self.print_error(f"Failed to create shortcuts: {e}")
    
    def run_tests(self):
        """Run basic system tests"""
        self.print_header("Running System Tests")
        
        all_passed = True
        
        # Test imports
        test_modules = ['cv2', 'PyQt5', 'numpy', 'pygame']
        for module in test_modules:
            try:
                __import__(module)
                self.print_success(f"{module} import successful")
            except ImportError:
                self.print_error(f"{module} not found")
                all_passed = False
        
        # Test camera
        try:
            import cv2
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                ret, _ = cap.read()
                cap.release()
                if ret:
                    self.print_success("Camera capture test passed")
                else:
                    self.print_error("Camera capture test failed")
                    all_passed = False
            else:
                self.print_error("Could not open camera")
                all_passed = False
        except Exception as e:
            self.print_error(f"Camera test failed: {e}")
            all_passed = False
        
        return all_passed
    
    def print_next_steps(self):
        """Print next steps"""
        self.print_header("Installation Complete!")
        
        print("Next steps:")
        print(f"1. Navigate to project directory: cd {self.project_dir}")
        print("2. Run the application: python main.py")
        print("3. Click 'START MONITORING' to begin")
        print("4. Configure settings in the Settings tab")
        print("\nFor more information, see README.md")
        print("\nOptional configurations:")
        print("- Edit config.py for advanced settings")
        print("- Set up Telegram token in Settings tab")
        print("- Add known faces to 'known_faces' directory")
    
    def run_installer(self):
        """Run complete installation"""
        print("\n")
        print("╔════════════════════════════════════════════════════════╗")
        print("║  Smart Intruder Alert System - Installation Wizard    ║")
        print("╚════════════════════════════════════════════════════════╝")
        
        # Check Python version
        if not self.check_python_version():
            self.print_error("Installation aborted")
            return False
        
        # Check camera
        if not self.check_camera():
            response = input("Camera not detected. Continue anyway? [y/n]: ").lower()
            if response != 'y':
                return False
        
        # Install dependencies
        if not self.install_dependencies():
            return False
        
        # Offer optional features
        self.install_optional_features()
        
        # Create directories
        self.create_directories()
        
        # Create config files
        self.create_config_files()
        
        # Create shortcuts
        self.create_shortcuts()
        
        # Run tests
        if not self.run_tests():
            response = input("\nSome tests failed. Continue anyway? [y/n]: ").lower()
            if response != 'y':
                return False
        
        # Print next steps
        self.print_next_steps()
        
        return True


def main():
    """Main entry point"""
    installer = Installer()
    success = installer.run_installer()
    
    if success:
        print("\n✓ Installation successful!\n")
        sys.exit(0)
    else:
        print("\n✗ Installation failed!\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
