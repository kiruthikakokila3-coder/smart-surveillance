#!/usr/bin/env python3
"""
Smart Intruder Alert System - Launcher
Simple launcher to run the application or utilities
"""

import sys
import subprocess
import platform
from pathlib import Path


class Launcher:
    """Launcher for Smart Intruder Alert System"""
    
    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.os_type = platform.system()
    
    def print_menu(self):
        """Display main menu"""
        print("\n")
        print("╔════════════════════════════════════════════════════════╗")
        print("║  Smart Intruder Alert System - Main Launcher          ║")
        print("╚════════════════════════════════════════════════════════╝")
        print("\nSelect an option:")
        print("  1. Run Main Application")
        print("  2. Run Setup Wizard")
        print("  3. Run System Tests")
        print("  4. Configure Settings")
        print("  5. View Quick Start Guide")
        print("  6. View Developer Guide")
        print("  7. Open Documentation")
        print("  8. Exit")
        print("\n")
    
    def run_main(self):
        """Run main application"""
        print("\nLaunching Smart Intruder Alert System...")
        try:
            subprocess.call([sys.executable, "main.py"], cwd=self.project_dir)
        except Exception as e:
            print(f"Error launching application: {e}")
    
    def run_setup(self):
        """Run setup wizard"""
        print("\nRunning Setup Wizard...")
        try:
            subprocess.call([sys.executable, "setup.py"], cwd=self.project_dir)
        except Exception as e:
            print(f"Error running setup: {e}")
    
    def run_tests(self):
        """Run system tests"""
        print("\nRunning System Tests...")
        try:
            subprocess.call([sys.executable, "test_system.py"], cwd=self.project_dir)
        except Exception as e:
            print(f"Error running tests: {e}")
    
    def run_config(self):
        """Run configuration manager"""
        print("\nRunning Configuration Manager...")
        try:
            subprocess.call([sys.executable, "config_manager.py"], cwd=self.project_dir)
        except Exception as e:
            print(f"Error running config manager: {e}")
    
    def show_quickstart(self):
        """Show quick start guide"""
        print("\nDisplaying Quick Start Guide...")
        try:
            subprocess.call([sys.executable, "quickstart.py"], cwd=self.project_dir)
        except Exception as e:
            print(f"Error displaying guide: {e}")
    
    def show_developer_guide(self):
        """Show developer guide"""
        print("\nDisplaying Developer Guide...")
        try:
            subprocess.call([sys.executable, "developer_guide.py"], cwd=self.project_dir)
        except Exception as e:
            print(f"Error displaying guide: {e}")
    
    def open_readme(self):
        """Open README.md"""
        readme_path = self.project_dir / "README.md"
        
        if not readme_path.exists():
            print("README.md not found")
            return
        
        print(f"\nOpening {readme_path}...")
        
        try:
            if self.os_type == 'Windows':
                import os
                os.startfile(readme_path)
            elif self.os_type == 'Darwin':  # macOS
                subprocess.call(['open', readme_path])
            else:  # Linux
                subprocess.call(['xdg-open', readme_path])
        except Exception as e:
            # Fallback: print the file
            print(f"Could not open file: {e}")
            try:
                with open(readme_path, 'r', encoding='utf-8') as f:
                    print(f.read())
            except Exception as e2:
                print(f"Error reading file: {e2}")
    
    def run(self):
        """Run launcher"""
        while True:
            self.print_menu()
            choice = input("Enter your choice (1-8): ").strip()
            
            if choice == '1':
                self.run_main()
            elif choice == '2':
                self.run_setup()
            elif choice == '3':
                self.run_tests()
            elif choice == '4':
                self.run_config()
            elif choice == '5':
                self.show_quickstart()
            elif choice == '6':
                self.show_developer_guide()
            elif choice == '7':
                self.open_readme()
            elif choice == '8':
                print("\nGoodbye!\n")
                break
            else:
                print("Invalid choice, please try again")


def main():
    """Main entry point"""
    launcher = Launcher()
    launcher.run()


if __name__ == "__main__":
    main()
