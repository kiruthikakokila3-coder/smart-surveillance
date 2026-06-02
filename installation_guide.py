"""
Smart Intruder Alert System - Complete Installation & Getting Started Guide
This file provides step-by-step instructions to get the system up and running
"""

INSTALLATION_GUIDE = """
╔════════════════════════════════════════════════════════════════════════════╗
║       Smart Intruder Alert System - Installation & Setup Guide           ║
║                    Complete Step-by-Step Instructions                     ║
╚════════════════════════════════════════════════════════════════════════════╝

📋 TABLE OF CONTENTS
─────────────────────────────────────────────────────────────────────────────
1. System Requirements
2. Pre-Installation Checklist
3. Installation Methods
4. Verification & Testing
5. First Launch
6. Configuration
7. Troubleshooting

═══════════════════════════════════════════════════════════════════════════════

1️⃣ SYSTEM REQUIREMENTS
─────────────────────────────────────────────────────────────────────────────

MINIMUM REQUIREMENTS:
  • Python 3.8 or newer
  • 2GB RAM
  • 500MB free disk space
  • Webcam (built-in or USB)
  • Windows 10+, macOS 10.14+, or modern Linux

RECOMMENDED:
  • Python 3.10 or newer
  • 4GB RAM
  • 2GB free disk space
  • USB 2.0+ webcam
  • Broadband internet (for notifications)

SUPPORTED OPERATING SYSTEMS:
  ✓ Windows 10/11 (64-bit or 32-bit)
  ✓ macOS 10.14+ (Intel & Apple Silicon)
  ✓ Linux (Ubuntu, Debian, Fedora, etc.)

═══════════════════════════════════════════════════════════════════════════════

2️⃣ PRE-INSTALLATION CHECKLIST
─────────────────────────────────────────────────────────────────────────────

Before installing, verify:

□ Python 3.8+ is installed
  $ python --version
  or
  $ python3 --version

□ pip is available
  $ pip --version
  or
  $ pip3 --version

□ Camera is accessible
  • Ensure no other application is using the camera
  • Check camera permissions in system settings
  • Test camera with built-in camera app

□ Internet connection (optional, for notifications)

□ Administrator access (may be needed for some installations)

═══════════════════════════════════════════════════════════════════════════════

3️⃣ INSTALLATION METHODS
─────────────────────────────────────────────────────────────────────────────

METHOD 1: AUTOMATED SETUP WIZARD (RECOMMENDED)
───────────────────────────────────────────────────────────────────────────────

This is the easiest method. It handles everything automatically.

STEP 1: Navigate to Project Directory
  $ cd smart-intruder-alert

STEP 2: Run Setup Wizard
  $ python setup.py

STEP 3: Follow On-Screen Instructions
  • The wizard will check Python version
  • Verify camera access
  • Install dependencies
  • Create directories
  • Run tests

ESTIMATED TIME: 5-10 minutes

═══════════════════════════════════════════════════════════════════════════════

METHOD 2: MANUAL INSTALLATION
───────────────────────────────────────────────────────────────────────────────

For advanced users or troubleshooting:

STEP 1: Create Virtual Environment (Optional but Recommended)
  $ python -m venv venv
  
  Activate it:
  On Windows:
    $ venv\\Scripts\\activate
  On macOS/Linux:
    $ source venv/bin/activate

STEP 2: Upgrade pip
  $ pip install --upgrade pip

STEP 3: Install Requirements
  $ pip install -r requirements.txt

STEP 4: Verify Installation
  $ python test_system.py

STEP 5: Create Directories
  $ mkdir captures logs assets known_faces

ESTIMATED TIME: 10-15 minutes

═══════════════════════════════════════════════════════════════════════════════

METHOD 3: USING LAUNCHER MENU
───────────────────────────────────────────────────────────────────────────────

After initial installation:

STEP 1: Run Launcher
  $ python launcher.py

STEP 2: Select "Run Setup Wizard" (Option 2)

STEP 3: Follow wizard instructions

═══════════════════════════════════════════════════════════════════════════════

4️⃣ VERIFICATION & TESTING
─────────────────────────────────────────────────────────────────────────────

Verify Installation Success:

STEP 1: Run System Test
  $ python test_system.py

Expected Output:
  ✓ Python version check
  ✓ Camera access verification
  ✓ All library imports
  ✓ Performance metrics
  ✓ 8+ tests should pass

STEP 2: Check Directory Structure
  $ ls -la
  
  Should show:
  • captures/
  • logs/
  • assets/
  • known_faces/
  • main.py
  • config.py
  • requirements.txt
  • etc.

STEP 3: Test Camera Access
  $ python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"
  
  Should print: True

═══════════════════════════════════════════════════════════════════════════════

5️⃣ FIRST LAUNCH
─────────────────────────────────────────────────────────────────────────────

LAUNCHING THE APPLICATION:

Option A: Direct Launch
  $ python main.py

Option B: Using Launcher Menu
  $ python launcher.py
  Select: 1. Run Main Application

Option C: Windows Desktop Shortcut
  • Double-click "Smart Intruder Alert.bat" on desktop
  (Created by setup wizard)

FIRST RUN EXPERIENCE:

1. GUI Window Opens
   • Dark-themed interface loads
   • Video feed area shows black (camera not started)
   • All controls are ready

2. Grant Permissions
   • Click "Allow" if system prompts for camera access
   • Click "Allow" for microphone access (if prompted)

3. System Status
   • Green circle + text should show "MONITORING OFF"
   • All buttons should be responsive

4. Test Components
   • Click "Test Alarm" - should hear beep
   • Click "Take Screenshot" - image saved to captures/
   • Check "Settings" tab - all options visible

═══════════════════════════════════════════════════════════════════════════════

6️⃣ CONFIGURATION
─────────────────────────────────────────────────────────────────────────────

INITIAL CONFIGURATION (First Time):

1. Open Configuration Manager
   $ python config_manager.py

2. Configure Detection Settings
   • Enable Motion Detection: Yes (recommended)
   • Enable Face Detection: Yes (recommended)
   • Enable Night Mode: Yes (recommended)
   • Set Sensitivity: 7 (adjust to your environment)

3. Configure Alarm Settings
   • Enable Alarm: Yes (if you want audio alerts)
   • Auto Screenshot: Yes (capture evidence)
   • Volume: 80% (adjust to preference)
   • Duration: 3 seconds (adjust as needed)

4. (Optional) Configure Telegram
   • Get Telegram Bot Token from @BotFather
   • Get Chat ID
   • Enter in Configuration Manager
   • Test connection

5. (Optional) Configure Email
   • For Gmail: Generate app password
   • Enter credentials
   • Test connection

SAVING CONFIGURATION:
  • All settings auto-saved to settings.json
  • Can be manually edited if needed
  • Settings persist between sessions

═══════════════════════════════════════════════════════════════════════════════

7️⃣ TROUBLESHOOTING COMMON ISSUES
─────────────────────────────────────────────────────────────────────────────

❌ ISSUE: "Python command not found"
✓ SOLUTION:
  • Check if Python is installed: python --version
  • On some systems use: python3 instead of python
  • Add Python to PATH (Windows)
  • Restart terminal after installation

❌ ISSUE: "No module named 'cv2'"
✓ SOLUTION:
  • Run: pip install opencv-python
  • If using virtual env, ensure it's activated
  • Try: pip install -r requirements.txt

❌ ISSUE: "Camera not opening"
✓ SOLUTION:
  • Close other camera apps (Zoom, Skype, etc.)
  • Check system camera permissions
  • Try different USB port (if external camera)
  • Restart computer
  • Check Device Manager for camera

❌ ISSUE: "No sound from alarm"
✓ SOLUTION:
  • Check system volume (not muted)
  • Increase volume in Settings tab
  • Test alarm with "Test Alarm" button
  • Check if audio drivers installed
  • Try different audio output device

❌ ISSUE: "Application crashes on startup"
✓ SOLUTION:
  • Run: python test_system.py
  • Check error messages in console
  • Ensure all dependencies installed: pip install -r requirements.txt
  • Try clean install of libraries
  • Check Python version (3.8+)

❌ ISSUE: "Too many false alerts"
✓ SOLUTION:
  • Reduce sensitivity (e.g., 5 instead of 7)
  • Improve lighting in the room
  • Move camera away from moving objects
  • Close curtains/blinds to reduce reflections
  • Position camera to minimize motion

❌ ISSUE: "High CPU usage / Slow FPS"
✓ SOLUTION:
  • Reduce camera resolution in config.py
  • Disable face detection if not needed
  • Disable night mode if not needed
  • Close other applications
  • Check CPU temperature

❌ ISSUE: "Telegram notifications not working"
✓ SOLUTION:
  • Verify internet connection
  • Check bot token and chat ID
  • Run: python config_manager.py
  • Re-enter credentials
  • Ensure bot is not blocked

═══════════════════════════════════════════════════════════════════════════════

🎯 QUICK START AFTER INSTALLATION
─────────────────────────────────────────────────────────────────────────────

1. Launch application: python main.py
2. Wait for GUI to load (5-10 seconds)
3. Click "TEST ALARM" to verify sound works
4. Go to Settings and configure preferences
5. Click "START MONITORING"
6. You should see live video feed
7. Try moving in front of camera
8. System should detect motion/faces
9. Test alert system

═══════════════════════════════════════════════════════════════════════════════

📱 SETTING UP TELEGRAM NOTIFICATIONS
─────────────────────────────────────────────────────────────────────────────

Complete guide for receiving alerts on your phone:

STEP 1: Create Telegram Bot
  • Open Telegram
  • Search for @BotFather
  • Send: /newbot
  • Follow prompts
  • Save the TOKEN

STEP 2: Get Your Chat ID
  • Create a chat with your new bot
  • Send a message to the bot
  • Visit: https://api.telegram.org/botYOUR_TOKEN/getUpdates
  • Replace YOUR_TOKEN with your actual token
  • Find "chat": {"id": YOUR_CHAT_ID}
  • Save YOUR_CHAT_ID

STEP 3: Configure in Application
  • Run: python config_manager.py
  • Select: Configure Telegram Notifications
  • Enter token
  • Enter chat ID
  • Test connection

STEP 4: Enable in Main App
  • Go to Settings tab
  • Enable Telegram Alerts
  • Save

═══════════════════════════════════════════════════════════════════════════════

📊 PERFORMANCE OPTIMIZATION
─────────────────────────────────────────────────────────────────────────────

If experiencing lag or high CPU usage:

1. Reduce Camera Resolution
   Edit config.py:
   FRAME_WIDTH = 320   (instead of 640)
   FRAME_HEIGHT = 240  (instead of 480)

2. Disable Unnecessary Features
   • Disable face detection if only need motion
   • Disable night mode if not used at night
   • Disable Telegram if not needed

3. Increase Motion Detection Threshold
   Edit config.py:
   MOTION_THRESHOLD = 1000  (instead of 500)

4. Adjust Sensitivity
   In Settings: Set sensitivity to lower value (3-5)

5. System Resources
   • Close other applications
   • Check available RAM (should have >1GB free)
   • Check disk space (should have >500MB free)

═══════════════════════════════════════════════════════════════════════════════

🔒 SECURITY BEST PRACTICES
─────────────────────────────────────────────────────────────────────────────

1. Local Processing
   • All video processing happens locally
   • No data sent to external servers by default
   • Your privacy is protected

2. Credential Security
   • Store passwords securely
   • Don't share Telegram token or chat ID
   • Use app-specific passwords for email
   • Revoke compromised credentials

3. File Security
   • Keep captures folder secure (sensitive images)
   • Restrict access to logs (may contain details)
   • Use strong encryption for sensitive data
   • Regular backups of important captures

4. Network Security
   • Use VPN if sending notifications over public WiFi
   • Keep Python and libraries updated
   • Install security updates promptly

═══════════════════════════════════════════════════════════════════════════════

📚 NEXT STEPS
─────────────────────────────────────────────────────────────────────────────

After Installation:

1. Read README.md for complete documentation
2. Review QUICKSTART.txt for 5-minute overview
3. Configure your preferences in Settings
4. Add known faces to known_faces/ (optional)
5. Set up Telegram/Email (optional)
6. Test all features
7. Adjust sensitivity for your environment
8. Consider enabling auto-launch on startup

═══════════════════════════════════════════════════════════════════════════════

🆘 GETTING HELP
─────────────────────────────────────────────────────────────────────────────

Having issues?

1. Check Troubleshooting Section (above)
2. Run system tests: python test_system.py
3. Review log files in logs/ directory
4. Check settings.json for configuration
5. Read error messages carefully
6. Try fresh installation if all else fails

═══════════════════════════════════════════════════════════════════════════════

⚖️ LEGAL COMPLIANCE
─────────────────────────────────────────────────────────────────────────────

IMPORTANT: Ensure compliance with:

1. Local Laws
   • Wiretapping and recording laws
   • Privacy regulations
   • Surveillance equipment rules

2. GDPR Compliance (if in EU)
   • Don't process personal data of others
   • Secure data properly
   • Respect privacy rights

3. Consent
   • Don't record others without consent
   • Inform about surveillance (if applicable)
   • Follow workplace recording policies

4. Data Security
   • Encrypt sensitive data
   • Secure file access
   • Backup important files
   • Dispose of data securely

═══════════════════════════════════════════════════════════════════════════════

✅ INSTALLATION COMPLETE!
─────────────────────────────────────────────────────────────────────────────

Congratulations! Your Smart Intruder Alert System is now installed and ready.

Next: Launch the application and enjoy secure monitoring!

$ python main.py

Happy monitoring! 🔒

═══════════════════════════════════════════════════════════════════════════════

Version: 1.0
Last Updated: 2024
Status: Production Ready
Support: See README.md for detailed documentation
"""


def print_guide():
    """Print installation guide"""
    print(INSTALLATION_GUIDE)


def save_guide():
    """Save guide to file"""
    try:
        with open("INSTALLATION_GUIDE.txt", "w", encoding="utf-8") as f:
            f.write(INSTALLATION_GUIDE)
        print("✓ Installation Guide saved to INSTALLATION_GUIDE.txt")
    except Exception as e:
        print(f"✗ Error saving guide: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--save":
        save_guide()
    else:
        print_guide()
