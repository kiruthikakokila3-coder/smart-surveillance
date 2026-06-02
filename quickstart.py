"""
Quick Start Guide Generator
Creates quick start instructions for the system
"""

QUICK_START_GUIDE = """
╔════════════════════════════════════════════════════════════════════════════╗
║         Smart Intruder Alert System - Quick Start Guide                   ║
╚════════════════════════════════════════════════════════════════════════════╝

📋 TABLE OF CONTENTS
─────────────────────────────────────────────────────────────────────────────
1. Initial Setup
2. First Run
3. Basic Operations
4. Advanced Features
5. Troubleshooting

═══════════════════════════════════════════════════════════════════════════════

1️⃣  INITIAL SETUP
───────────────────────────────────────────────────────────────────────────────

A. Install Dependencies
   $ pip install -r requirements.txt

B. Run Setup Wizard (Recommended)
   $ python setup.py
   
   The wizard will:
   ✓ Check Python version compatibility
   ✓ Verify camera access
   ✓ Install all required packages
   ✓ Create necessary directories
   ✓ Run system tests

C. Manual Installation
   $ pip install opencv-python numpy PyQt5 pygame requests

═══════════════════════════════════════════════════════════════════════════════

2️⃣  FIRST RUN
───────────────────────────────────────────────────────────────────────────────

Step 1: Launch Application
   $ python main.py

Step 2: Grant Permissions
   • Allow camera access when prompted
   • Check system tray for any permission dialogs

Step 3: Test the System
   • Click "Test Alarm" button to verify sound works
   • Check that video feed displays correctly
   • Verify Settings tab loads without errors

Step 4: Basic Configuration
   • Go to Settings tab
   • Enable desired detection features
   • Adjust sensitivity to your environment

═══════════════════════════════════════════════════════════════════════════════

3️⃣  BASIC OPERATIONS
───────────────────────────────────────────────────────────────────────────────

▶ START MONITORING
   • Click "▶ START MONITORING" button
   • Green indicator shows system is active
   • Video feed appears in main window
   • Motion/faces are highlighted

⏹ STOP MONITORING
   • Click "⏹ STOP MONITORING" button
   • Red indicator shows system is idle
   • All detection stops

🔔 TEST ALARM
   • Verify alarm sound works
   • Check volume level

🔇 SILENCE ALARM
   • Stop active alarm if needed
   • Useful for testing purposes

📷 TAKE SCREENSHOT
   • Manually capture current frame
   • Saved to captures/ folder with timestamp

📊 MONITOR STATISTICS
   • Total Frames: processed frame count
   • Motion Frames: frames with detected motion
   • Face Frames: frames with detected faces
   • Alerts Triggered: number of security incidents
   • Threat Level: current security status

═══════════════════════════════════════════════════════════════════════════════

4️⃣  ADVANCED FEATURES
───────────────────────────────────────────────────────────────────────────────

A. TELEGRAM NOTIFICATIONS
   
   Setup:
   1. Chat with @BotFather on Telegram
   2. Create new bot and get token
   3. Send a message to your bot
   4. Visit: https://api.telegram.org/botYOUR_TOKEN/getUpdates
   5. Find your chat ID
   6. Run: python config_manager.py → Select option 1
   7. Enter token and chat ID

   Features:
   ✓ Real-time alert messages
   ✓ Screenshot attachment
   ✓ Timestamp information

B. EMAIL NOTIFICATIONS
   
   Setup:
   1. Enable 2-factor authentication (Gmail)
   2. Generate app password
   3. Run: python config_manager.py → Select option 2
   4. Enter email credentials
   5. Set recipient emails

   Features:
   ✓ Email alerts to multiple recipients
   ✓ Screenshot attachments
   ✓ Event summaries

C. NIGHT MODE
   
   • Automatically activates in low-light conditions
   • Enhances video for better detection
   • No manual activation needed
   • Can be toggled in Settings

D. FACE RECOGNITION (Optional)
   
   Setup:
   1. pip install face_recognition
   2. Create "known_faces" directory
   3. Add subdirectory for each person
   4. Add photos of known persons
   5. System identifies known vs unknown

═══════════════════════════════════════════════════════════════════════════════

5️⃣  TROUBLESHOOTING
───────────────────────────────────────────────────────────────────────────────

❌ ISSUE: Camera not opening
   ✓ Solution 1: Close other camera apps
   ✓ Solution 2: Check camera permissions in system settings
   ✓ Solution 3: Try different USB port if external camera
   ✓ Solution 4: Restart application

❌ ISSUE: No sound from alarm
   ✓ Solution 1: Check system volume settings
   ✓ Solution 2: Increase volume slider in Settings
   ✓ Solution 3: Test alarm with "Test Alarm" button
   ✓ Solution 4: Check if alarm is disabled in Settings

❌ ISSUE: Too many false alarms
   ✓ Solution 1: Reduce sensitivity (lower value = fewer alarms)
   ✓ Solution 2: Reduce room lighting/reflections
   ✓ Solution 3: Position camera away from moving objects
   ✓ Solution 4: Disable motion detection temporarily

❌ ISSUE: High CPU usage / Lag
   ✓ Solution 1: Reduce camera resolution in config.py
   ✓ Solution 2: Disable face detection if not needed
   ✓ Solution 3: Disable night mode processing
   ✓ Solution 4: Close other applications

❌ ISSUE: Telegram not sending
   ✓ Solution 1: Verify internet connection
   ✓ Solution 2: Check token and chat ID
   ✓ Solution 3: Run config_manager.py to reconfigure
   ✓ Solution 4: Check firewall settings

❌ ISSUE: Screenshots not saving
   ✓ Solution 1: Check write permissions for captures/ folder
   ✓ Solution 2: Ensure captures/ directory exists
   ✓ Solution 3: Check disk space availability
   ✓ Solution 4: Run setup.py to recreate directories

═══════════════════════════════════════════════════════════════════════════════

📁 FILE LOCATIONS
───────────────────────────────────────────────────────────────────────────────
• Captured Images: captures/
• Event Logs: logs/intruder_alert.log
• Settings: settings.json
• Configuration: config.py

═══════════════════════════════════════════════════════════════════════════════

🔧 RECOMMENDED SETTINGS
───────────────────────────────────────────────────────────────────────────────

For Office/Workspace:
  • Sensitivity: 6-7
  • Motion Detection: Enabled
  • Face Detection: Enabled
  • Night Mode: Enabled
  • Alarm Duration: 3-5 seconds

For Bedroom:
  • Sensitivity: 8-9
  • Motion Detection: Enabled
  • Face Detection: Enabled
  • Night Mode: Enabled
  • Alarm Duration: 1-2 seconds

For Outdoor/High Traffic Area:
  • Sensitivity: 4-5
  • Motion Detection: Enabled
  • Face Detection: Optional
  • Night Mode: Enabled if used at night
  • Alarm Duration: 2-3 seconds

═══════════════════════════════════════════════════════════════════════════════

📚 NEXT STEPS
───────────────────────────────────────────────────────────────────────────────
1. Read README.md for detailed documentation
2. Review config.py for advanced settings
3. Add known faces to known_faces/ directory (optional)
4. Configure Telegram or Email notifications
5. Test system with manual movements
6. Adjust sensitivity for your environment
7. Enable auto-launch on system startup (advanced)

═══════════════════════════════════════════════════════════════════════════════

🆘 SUPPORT
───────────────────────────────────────────────────────────────────────────────
• Check logs in logs/ directory
• Run config_manager.py for configuration help
• Review troubleshooting section above
• Check GitHub issues if available

═══════════════════════════════════════════════════════════════════════════════

⚖️ LEGAL NOTICE
───────────────────────────────────────────────────────────────────────────────
• Use this system only on your own devices
• Respect wiretapping laws in your jurisdiction
• Do not use to surveil others without consent
• Follow all local recording and privacy regulations

═══════════════════════════════════════════════════════════════════════════════

Happy monitoring! 🔒

Smart Intruder Alert System v1.0
"""


def print_guide():
    """Print the quick start guide"""
    print(QUICK_START_GUIDE)


def save_guide():
    """Save guide to file"""
    try:
        with open("QUICKSTART.txt", "w", encoding="utf-8") as f:
            f.write(QUICK_START_GUIDE)
        print("✓ Quick Start Guide saved to QUICKSTART.txt")
    except Exception as e:
        print(f"✗ Error saving guide: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--save":
        save_guide()
    else:
        print_guide()
