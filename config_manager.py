"""
Configuration Management Tool for Smart Intruder Alert System
Helps configure Telegram, email, and other services
"""

import os
import sys
import json
from pathlib import Path


class ConfigManager:
    """Manage application configuration"""
    
    def __init__(self):
        self.config_file = Path("settings.json")
        self.settings = self.load_settings()
    
    def load_settings(self):
        """Load settings from JSON file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading settings: {e}")
                return self.get_default_settings()
        return self.get_default_settings()
    
    def get_default_settings(self):
        """Get default settings"""
        return {
            'motion_enabled': True,
            'face_detection_enabled': True,
            'night_mode_enabled': True,
            'alarm_enabled': True,
            'auto_screenshot': True,
            'telegram_enabled': False,
            'telegram_token': '',
            'telegram_chat_id': '',
            'email_enabled': False,
            'email_sender': '',
            'email_password': '',
            'email_recipients': [],
            'sensitivity': 7,
            'alarm_volume': 0.8,
            'alarm_duration': 3
        }
    
    def save_settings(self):
        """Save settings to JSON file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.settings, f, indent=4)
            print("✓ Settings saved successfully")
            return True
        except Exception as e:
            print(f"✗ Error saving settings: {e}")
            return False
    
    def configure_telegram(self):
        """Configure Telegram notifications"""
        print("\n" + "=" * 50)
        print("TELEGRAM CONFIGURATION")
        print("=" * 50)
        
        print("\nSteps to set up Telegram:")
        print("1. Open Telegram and search for @BotFather")
        print("2. Send /newbot and follow instructions")
        print("3. Get your API token")
        print("4. Send a message to your bot")
        print("5. Visit: https://api.telegram.org/botYOUR_TOKEN/getUpdates")
        print("6. Find your 'chat': {'id': YOUR_CHAT_ID}")
        print("\nLearn more: https://core.telegram.org/bots")
        
        token = input("\nEnter Telegram Bot Token: ").strip()
        if not token:
            print("Telegram configuration cancelled")
            return
        
        chat_id = input("Enter Chat ID: ").strip()
        if not chat_id:
            print("Telegram configuration cancelled")
            return
        
        self.settings['telegram_token'] = token
        self.settings['telegram_chat_id'] = chat_id
        self.settings['telegram_enabled'] = True
        
        # Test connection
        if self.test_telegram_connection(token, chat_id):
            self.save_settings()
            print("✓ Telegram configured successfully!")
        else:
            print("✗ Telegram connection test failed")
            self.settings['telegram_enabled'] = False
    
    def test_telegram_connection(self, token, chat_id):
        """Test Telegram connection"""
        try:
            import requests
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            data = {
                'chat_id': chat_id,
                'text': '🔐 Smart Intruder Alert System - Configuration Test\n\nIf you see this message, Telegram integration is working!'
            }
            response = requests.post(url, data=data, timeout=5)
            return response.ok
        except Exception as e:
            print(f"Connection test error: {e}")
            return False
    
    def configure_email(self):
        """Configure Email notifications"""
        print("\n" + "=" * 50)
        print("EMAIL CONFIGURATION")
        print("=" * 50)
        
        print("\nFor Gmail:")
        print("1. Enable 2-factor authentication")
        print("2. Generate app password: myaccount.google.com/apppasswords")
        print("3. Use 16-character password below")
        print("\nLearn more: https://support.google.com/accounts/answer/185833")
        
        sender = input("\nEnter sender email address: ").strip()
        if not sender:
            print("Email configuration cancelled")
            return
        
        password = input("Enter app password: ").strip()
        if not password:
            print("Email configuration cancelled")
            return
        
        recipients = input("Enter recipient emails (comma-separated): ").strip()
        if not recipients:
            print("Email configuration cancelled")
            return
        
        self.settings['email_sender'] = sender
        self.settings['email_password'] = password
        self.settings['email_recipients'] = [e.strip() for e in recipients.split(',')]
        self.settings['email_enabled'] = True
        
        # Test connection
        if self.test_email_connection(sender, password):
            self.save_settings()
            print("✓ Email configured successfully!")
        else:
            print("✗ Email connection test failed")
            self.settings['email_enabled'] = False
    
    def test_email_connection(self, sender, password):
        """Test email connection"""
        try:
            import smtplib
            server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
            server.login(sender, password)
            server.quit()
            return True
        except Exception as e:
            print(f"Email test error: {e}")
            return False
    
    def configure_detection(self):
        """Configure detection settings"""
        print("\n" + "=" * 50)
        print("DETECTION SETTINGS")
        print("=" * 50)
        
        print("\nCurrent settings:")
        print(f"1. Motion Detection: {self.settings['motion_enabled']}")
        print(f"2. Face Detection: {self.settings['face_detection_enabled']}")
        print(f"3. Night Mode: {self.settings['night_mode_enabled']}")
        print(f"4. Sensitivity: {self.settings['sensitivity']}/10")
        
        motion = input("\nEnable motion detection? [y/n]: ").lower() == 'y'
        self.settings['motion_enabled'] = motion
        
        face = input("Enable face detection? [y/n]: ").lower() == 'y'
        self.settings['face_detection_enabled'] = face
        
        night = input("Enable night mode? [y/n]: ").lower() == 'y'
        self.settings['night_mode_enabled'] = night
        
        try:
            sensitivity = int(input("Set sensitivity (1-10): "))
            self.settings['sensitivity'] = max(1, min(10, sensitivity))
        except ValueError:
            print("Invalid sensitivity value, keeping current")
        
        self.save_settings()
        print("✓ Detection settings updated!")
    
    def configure_alarm(self):
        """Configure alarm settings"""
        print("\n" + "=" * 50)
        print("ALARM SETTINGS")
        print("=" * 50)
        
        print("\nCurrent settings:")
        print(f"1. Alarm Enabled: {self.settings['alarm_enabled']}")
        print(f"2. Auto Screenshot: {self.settings['auto_screenshot']}")
        print(f"3. Volume: {int(self.settings['alarm_volume'] * 100)}%")
        print(f"4. Duration: {self.settings['alarm_duration']}s")
        
        alarm = input("\nEnable alarm? [y/n]: ").lower() == 'y'
        self.settings['alarm_enabled'] = alarm
        
        screenshot = input("Auto-capture screenshots? [y/n]: ").lower() == 'y'
        self.settings['auto_screenshot'] = screenshot
        
        try:
            volume = int(input("Set volume (0-100): "))
            self.settings['alarm_volume'] = max(0, min(100, volume)) / 100
        except ValueError:
            print("Invalid volume value, keeping current")
        
        try:
            duration = int(input("Set alarm duration in seconds (1-30): "))
            self.settings['alarm_duration'] = max(1, min(30, duration))
        except ValueError:
            print("Invalid duration value, keeping current")
        
        self.save_settings()
        print("✓ Alarm settings updated!")
    
    def view_settings(self):
        """View all current settings"""
        print("\n" + "=" * 50)
        print("CURRENT SETTINGS")
        print("=" * 50 + "\n")
        
        for key, value in self.settings.items():
            if key == 'email_password':
                print(f"{key}: {'*' * len(value) if value else 'Not set'}")
            else:
                print(f"{key}: {value}")
    
    def reset_settings(self):
        """Reset settings to default"""
        response = input("\nReset all settings to default? This cannot be undone. [y/n]: ")
        if response.lower() == 'y':
            self.settings = self.get_default_settings()
            self.save_settings()
            print("✓ Settings reset to default!")
    
    def main_menu(self):
        """Display main configuration menu"""
        while True:
            print("\n" + "=" * 50)
            print("SMART INTRUDER ALERT - CONFIGURATION TOOL")
            print("=" * 50)
            print("\n1. Configure Telegram Notifications")
            print("2. Configure Email Notifications")
            print("3. Configure Detection Settings")
            print("4. Configure Alarm Settings")
            print("5. View Current Settings")
            print("6. Reset to Default Settings")
            print("7. Exit")
            
            choice = input("\nSelect option (1-7): ").strip()
            
            if choice == '1':
                self.configure_telegram()
            elif choice == '2':
                self.configure_email()
            elif choice == '3':
                self.configure_detection()
            elif choice == '4':
                self.configure_alarm()
            elif choice == '5':
                self.view_settings()
            elif choice == '6':
                self.reset_settings()
            elif choice == '7':
                print("\nGoodbye!")
                break
            else:
                print("Invalid option, please try again")


def main():
    """Main entry point"""
    config_manager = ConfigManager()
    config_manager.main_menu()


if __name__ == "__main__":
    main()
