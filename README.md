# Smart Intruder Alert System

An AI-powered, real-time security system that uses your webcam to detect motion and faces, automatically triggering alarms, capturing screenshots, and sending notifications. Perfect for protecting your laptop, room, or workspace against unauthorized access.

## 🎯 Features

### Core Features
- **Real-time Motion Detection** - Detects any movement in the frame using advanced background subtraction
- **Face Detection** - Identifies when a person appears in the camera view
- **Automatic Alarm System** - Triggers loud audio alerts when threats are detected
- **Screenshot Capture** - Automatically captures and timestamps intruder photos
- **Night Mode Support** - Enhanced video processing for low-light conditions
- **Modern UI** - Clean, intuitive PyQt5 interface with dark theme

### Advanced Features
- **Face Recognition** - Identifies known vs unknown persons (requires face_recognition library)
- **Zone-based Detection** - Define specific areas for motion monitoring
- **Telegram Notifications** - Receive real-time alerts with photos via Telegram
- **Email Alerts** - Get notified via email about security incidents
- **Event Logging** - Comprehensive logging of all detection events
- **Pattern Analysis** - Detects suspicious behavior patterns
- **Performance Monitoring** - Real-time FPS and processing metrics

### Security Features
- **Privacy Focused** - All processing done locally on your machine
- **Customizable Sensitivity** - Adjust detection sensitivity from 1-10
- **Threat Level Indicators** - Visual indicators for threat assessment
- **Multiple Alert Levels** - Different responses for motion vs face detection
- **Persistent Logging** - Full audit trail of all events

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Windows, macOS, or Linux
- Webcam
- 2GB RAM minimum

### Installation

1. **Clone or download the project**
```bash
cd smart-intruder-alert
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

For advanced face recognition features (optional):
```bash
pip install face_recognition
```

For database support (optional):
```bash
pip install sqlite3
```

3. **Run the application**
```bash
python main.py
```

## 📖 Usage Guide

### Basic Operation

1. **Start Monitoring**
   - Click "▶ START MONITORING" button
   - The system will access your webcam
   - Green indicator shows active monitoring

2. **Monitor the Feed**
   - Live video appears in the main window
   - Motion is highlighted in orange
   - Detected faces are highlighted with green boxes

3. **Test the Alarm**
   - Click "🔔 Test Alarm" to verify alarm works
   - The alarm will play for 2 seconds

4. **Stop Monitoring**
   - Click "⏹ STOP MONITORING" to stop
   - Red indicator shows system is idle

### Configuration

#### Controls Tab
- **START/STOP MONITORING** - Begin or end monitoring session
- **Test Alarm** - Verify alarm functionality
- **Silence Alarm** - Stop active alarm
- **Take Screenshot** - Manually capture current frame
- **Open Captures Folder** - View all saved screenshots

#### Settings Tab

**Detection Settings**
- **Motion Detection** - Enable/disable motion detection
- **Face Detection** - Enable/disable face detection
- **Night Mode** - Auto-enhance dark scenes

**Alarm Settings**
- **Enable Alarm** - Toggle audio alerts
- **Auto Screenshot** - Save images when alert triggers
- **Sensitivity** (1-10) - Higher values detect smaller motions
- **Volume** (0-100%) - Alarm volume level
- **Duration** (1-30s) - How long alarm plays

**Notifications**
- **Telegram Alerts** - Send messages to your phone (requires setup)

#### Statistics Tab
- **Total Frames** - Number of processed frames
- **Motion Detection Frames** - Frames with detected motion
- **Face Detection Frames** - Frames with detected faces
- **Alerts Triggered** - Number of security alerts
- **Monitoring Time** - Session duration
- **Threat Level** - Current security threat assessment
- **Detection Activity** - Visual progress bars

#### Events Tab
- **Event Log** - Recent security events with timestamps
- **Severity Levels** - INFO, WARNING, CRITICAL
- **Clear Events** - Reset the event log

## ⚙️ Configuration

### Telegram Notifications Setup

1. **Create a Telegram Bot**
   - Chat with [@BotFather](https://t.me/botfather) on Telegram
   - Create a new bot and get the API token
   
2. **Get Your Chat ID**
   - Send a message to your bot
   - Visit: `https://api.telegram.org/botYOUR_TOKEN/getUpdates`
   - Find your `chat_id` in the response

3. **Configure in Settings**
   - Edit the application settings in the UI
   - Enter your `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`
   - Enable Telegram alerts

### Email Notifications Setup

1. **Gmail Setup**
   - Enable 2-factor authentication
   - Generate an app password
   - Update config.py with credentials

## 🎨 Interface Overview

```
┌─────────────────────────────────────────┐
│         Smart Intruder Alert System     │
├──────────────────────┬──────────────────┤
│                      │   ● MONITORING   │
│                      │     ACTIVE       │
│                      │                  │
│    Live Video Feed   │  [Controls Tab]  │
│                      │  ▶ START         │
│                      │  ⏹ STOP          │
│                      │  🔔 Test Alarm   │
│                      │                  │
│                      │  [Settings Tab]  │
│                      │  [Stats Tab]     │
│                      │  [Events Tab]    │
└──────────────────────┴──────────────────┘
```

## 📊 File Structure

```
smart-intruder-alert/
├── main.py                      # Main application entry point
├── config.py                    # Configuration settings
├── detection_engine.py          # Motion/face detection engine
├── alarm_manager.py             # Alarm and notifications
├── advanced_features.py         # Advanced detection features
├── requirements.txt             # Python dependencies
├── captures/                    # Saved screenshots directory
├── logs/                        # Event logs directory
├── known_faces/                 # Face recognition training data
└── settings.json                # Saved user preferences
```

## 🔧 API & Customization

### Using the Detection Engine

```python
from detection_engine import FrameAnalyzer

analyzer = FrameAnalyzer()
result = analyzer.analyze_frame(
    frame,
    enable_motion=True,
    enable_face=True,
    enable_night_mode=True
)

print(f"Motion: {result['motion_detected']}")
print(f"Faces: {len(result['faces'])}")
print(f"Threat Level: {result['threat_level']}")
```

### Custom Alarm Sound

Replace the default alarm by modifying `alarm_manager.py`:

```python
# Load custom sound file
pygame.mixer.music.load("path/to/alarm.mp3")
pygame.mixer.music.play()
```

### Zone-Based Detection

```python
from advanced_features import AdvancedMotionAnalyzer

analyzer = AdvancedMotionAnalyzer(frame_shape)
analyzer.define_zone('entrance', [(0, 0), (100, 0), (100, 100), (0, 100)])
analyzer.define_zone('window', [(200, 200), (300, 200), (300, 300), (200, 300)])

zones = analyzer.analyze_motion_by_zone(frame)
```

## 🛡️ Security Best Practices

1. **Privacy**
   - All processing happens locally
   - No data sent to external servers by default
   - Only send data when explicitly configured

2. **Notification Security**
   - Use app-specific passwords for email
   - Revoke tokens if compromised
   - Enable 2FA on Telegram account

3. **Regular Updates**
   - Keep Python and libraries updated
   - Review and update detection thresholds
   - Calibrate for your environment

## 🐛 Troubleshooting

### Camera Not Opening
- Ensure no other application is using the camera
- Check camera permissions in system settings
- Try a different USB port if using external camera

### Alarm Not Playing
- Check volume settings in OS
- Verify `alarm_enabled` is True in Settings
- Test alarm with "Test Alarm" button

### High False Positives
- Reduce sensitivity (lower value = fewer false alarms)
- Enable night mode for low-light environments
- Adjust screen position away from light sources

### Performance Issues
- Close other applications
- Reduce camera resolution in config.py
- Disable advanced features you don't need

## 📈 Performance Specifications

- **Minimum FPS**: 15 fps (30 fps recommended)
- **Motion Detection Latency**: <100ms
- **Face Detection Latency**: <500ms
- **Memory Usage**: 150-300MB
- **CPU Usage**: 15-35% (varies by resolution and sensitivity)

## 🔄 Updates & Roadmap

### Planned Features
- [ ] Multiple camera support
- [ ] Person counting
- [ ] Activity heatmaps
- [ ] Web dashboard interface
- [ ] Mobile app integration
- [ ] Cloud storage for captures
- [ ] AI-powered behavior analysis
- [ ] Custom alert sounds library

## 📜 License

This project is provided as-is for personal and educational use. Use responsibly and respect privacy laws in your jurisdiction.

## ⚖️ Legal Notice

- Use this system only on your own devices and locations
- Respect wiretapping and recording laws in your area
- Do not use to surveil others without consent
- Follow local regulations regarding surveillance equipment

## 🤝 Contributing

Found a bug or have a feature suggestion? Feel free to contribute!

1. Test your changes thoroughly
2. Update documentation
3. Submit feedback

## 📞 Support

For issues and questions:
1. Check the Troubleshooting section
2. Review the logs in `logs/` directory
3. Check GitHub issues if available
4. Review event logs in the application

## 🎓 Learning Resources

- **OpenCV Documentation**: https://docs.opencv.org/
- **PyQt5 Guide**: https://doc.qt.io/qt-5/
- **Face Recognition**: https://github.com/ageitgey/face_recognition
- **Computer Vision**: https://en.wikipedia.org/wiki/Computer_vision

---

**Smart Intruder Alert System v1.0** - Protect what matters with AI-powered surveillance
