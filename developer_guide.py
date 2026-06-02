"""
Developer Guide and Integration Examples
Shows how to integrate Smart Intruder Alert System into other projects
"""

DEVELOPER_GUIDE = """
╔════════════════════════════════════════════════════════════════════════════╗
║         Smart Intruder Alert System - Developer Guide                    ║
╚════════════════════════════════════════════════════════════════════════════╝

This guide shows how to use the Smart Intruder Alert System components in
your own Python projects.

═══════════════════════════════════════════════════════════════════════════════

1. BASIC USAGE - Using Detection Engine
─────────────────────────────────────────────────────────────────────────────

import cv2
from detection_engine import FrameAnalyzer

# Initialize analyzer
analyzer = FrameAnalyzer()

# Open camera
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Analyze frame
    result = analyzer.analyze_frame(frame)
    
    # Check for detections
    if result['motion_detected']:
        print("Motion detected!")
    
    if len(result['faces']) > 0:
        print(f"Detected {len(result['faces'])} face(s)")
    
    print(f"Threat level: {result['threat_level']}")

cap.release()

═══════════════════════════════════════════════════════════════════════════════

2. MOTION DETECTION ONLY
─────────────────────────────────────────────────────────────────────────────

import cv2
from detection_engine import MotionDetector

# Create motion detector
motion_detector = MotionDetector(threshold=500)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Detect motion
    motion_detected, motion_mask, motion_pct = motion_detector.detect_motion(frame)
    
    if motion_detected:
        print(f"Motion detected: {motion_pct:.1f}%")
        
        # Show motion mask
        cv2.imshow("Motion", motion_mask)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

═══════════════════════════════════════════════════════════════════════════════

3. FACE DETECTION
─────────────────────────────────────────────────────────────────────────────

import cv2
from detection_engine import FaceDetector

# Create face detector
face_detector = FaceDetector()

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Detect faces
    faces, gray = face_detector.detect_faces(frame)
    
    # Draw rectangles around faces
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
    
    cv2.imshow("Face Detection", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

═══════════════════════════════════════════════════════════════════════════════

4. ALARM MANAGEMENT
─────────────────────────────────────────────────────────────────────────────

from alarm_manager import AlarmManager

# Create alarm manager
alarm = AlarmManager(volume=0.8)

# Play alarm for 3 seconds
alarm.play_alarm(duration=3)

# Change volume
alarm.set_volume(0.5)

# Stop alarm
alarm.stop_alarm()

═══════════════════════════════════════════════════════════════════════════════

5. SCREENSHOT CAPTURE
─────────────────────────────────────────────────────────────────────────────

import cv2
from alarm_manager import ScreenshotManager

screenshot_manager = ScreenshotManager()

cap = cv2.VideoCapture(0)
ret, frame = cap.read()

if ret:
    # Capture and save frame
    path = screenshot_manager.capture_frame(frame, "my_captures", "snapshot")
    print(f"Screenshot saved to: {path}")

cap.release()

═══════════════════════════════════════════════════════════════════════════════

6. EVENT LOGGING
─────────────────────────────────────────────────────────────────────────────

from alarm_manager import EventLogger

event_logger = EventLogger("my_logs/events.log")

# Log different types of events
event_logger.log_event("MOTION", "Motion detected in room", "WARNING")
event_logger.log_event("FACE", "Unknown person detected", "CRITICAL")
event_logger.log_event("ALARM", "Alarm triggered", "WARNING")

═══════════════════════════════════════════════════════════════════════════════

7. NOTIFICATION MANAGER
─────────────────────────────────────────────────────────────────────────────

from alarm_manager import NotificationManager

notif_manager = NotificationManager()

# Setup Telegram
notif_manager.setup_telegram(
    token="YOUR_BOT_TOKEN",
    chat_id="YOUR_CHAT_ID"
)

# Send alert
notif_manager.send_telegram_alert(
    "🚨 Security Alert\\nMotion detected at front door!",
    image_path="captures/intruder_001.jpg"
)

═══════════════════════════════════════════════════════════════════════════════

8. NIGHT MODE PROCESSING
─────────────────────────────────────────────────────────────────────────────

import cv2
from detection_engine import NightModeProcessor

night_processor = NightModeProcessor()

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Check if night mode is needed
    if night_processor.is_dark_frame(frame, threshold=50):
        # Apply night mode enhancement
        enhanced_frame = night_processor.apply_night_mode(
            frame,
            brightness=1.5,
            contrast=2.0
        )
        cv2.imshow("Night Mode", enhanced_frame)
    else:
        cv2.imshow("Normal", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

═══════════════════════════════════════════════════════════════════════════════

9. THREAT ANALYSIS
─────────────────────────────────────────────────────────────────────────────

import cv2
from detection_engine import FrameAnalyzer, ThreatAnalyzer

analyzer = FrameAnalyzer()
threat_analyzer = ThreatAnalyzer()

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    result = analyzer.analyze_frame(frame)
    
    # Update threat analysis
    threat_analyzer.update(result['threat_level'], len(result['faces']))
    
    # Get threat trend (average over last 10 frames)
    trend = threat_analyzer.get_threat_trend(window=10)
    anomaly_score = threat_analyzer.get_anomaly_score()
    
    print(f"Threat Trend: {trend:.2f}, Anomaly Score: {anomaly_score}")

cap.release()

═══════════════════════════════════════════════════════════════════════════════

10. ADVANCED MOTION ANALYSIS (ZONES)
─────────────────────────────────────────────────────────────────────────────

import cv2
from advanced_features import AdvancedMotionAnalyzer
import numpy as np

cap = cv2.VideoCapture(0)
ret, frame = cap.read()

# Create analyzer for this frame size
motion_analyzer = AdvancedMotionAnalyzer(frame.shape)

# Define detection zones
# Zone 1: Top-left corner
motion_analyzer.define_zone('entrance', 
    [(0, 0), (320, 0), (320, 240), (0, 240)]
)

# Zone 2: Bottom-right corner
motion_analyzer.define_zone('window',
    [(320, 240), (640, 240), (640, 480), (320, 480)]
)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Analyze motion by zone
    zones = motion_analyzer.analyze_motion_by_zone(frame)
    
    for zone_id, stats in zones.items():
        print(f"{zone_id}: {stats['motion_percentage']:.1f}% motion")

cap.release()

═══════════════════════════════════════════════════════════════════════════════

11. FACE RECOGNITION (KNOWN VS UNKNOWN)
─────────────────────────────────────────────────────────────────────────────

import cv2
from advanced_features import FaceRecognitionManager

# Create face recognition manager
face_mgr = FaceRecognitionManager(known_faces_dir='known_faces')

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Identify faces (known or unknown)
    faces = face_mgr.identify_faces(frame)
    
    for face_location, name, confidence in faces:
        top, right, bottom, left = face_location
        
        # Draw rectangle
        color = (0, 255, 0) if name != "UNKNOWN" else (0, 0, 255)
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Draw label
        label = f"{name} ({confidence:.2f})" if name != "UNKNOWN" else "UNKNOWN"
        cv2.putText(frame, label, (left, top-10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    
    cv2.imshow("Face Recognition", frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

═══════════════════════════════════════════════════════════════════════════════

12. PERFORMANCE MONITORING
─────────────────────────────────────────────────────────────────────────────

import cv2
import time
from advanced_features import PerformanceMonitor
from detection_engine import FrameAnalyzer

perf_monitor = PerformanceMonitor()
analyzer = FrameAnalyzer()

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Measure processing time
    start = time.time()
    result = analyzer.analyze_frame(frame)
    proc_time = time.time() - start
    
    # Record timing
    perf_monitor.record_processing_time(proc_time)
    perf_monitor.record_frame_time(proc_time)
    
    # Get statistics
    stats = perf_monitor.get_stats()
    print(f"FPS: {stats['fps']:.1f}, Processing: {stats['processing_time_ms']:.1f}ms")

cap.release()

═══════════════════════════════════════════════════════════════════════════════

13. COMPLETE INTEGRATION EXAMPLE
─────────────────────────────────────────────────────────────────────────────

import cv2
from detection_engine import FrameAnalyzer
from alarm_manager import AlarmManager, EventLogger, ScreenshotManager

class SecurityMonitor:
    def __init__(self):
        self.analyzer = FrameAnalyzer()
        self.alarm = AlarmManager(volume=0.7)
        self.logger = EventLogger("logs/events.log")
        self.screenshot_mgr = ScreenshotManager()
        self.alert_active = False
    
    def process_frame(self, frame):
        result = self.analyzer.analyze_frame(frame)
        
        if result['threat_level'] > 0:
            self.handle_threat(result, frame)
        
        return result
    
    def handle_threat(self, result, frame):
        if not self.alert_active:
            self.alert_active = True
            
            # Determine threat type
            threat_type = "FACE" if result['threat_level'] == 2 else "MOTION"
            
            # Log event
            self.logger.log_event(threat_type, f"{threat_type} detected", "WARNING")
            
            # Play alarm
            self.alarm.play_alarm(duration=3)
            
            # Capture screenshot
            path = self.screenshot_mgr.capture_frame(frame, "captures", "alert")
            
            # Reset flag after delay
            import threading
            threading.Timer(5, lambda: setattr(self, 'alert_active', False)).start()
    
    def run(self, camera_id=0):
        cap = cv2.VideoCapture(camera_id)
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                result = self.process_frame(frame)
                
                # Display results
                display_frame = frame.copy()
                if result['motion_detected']:
                    cv2.putText(display_frame, "MOTION DETECTED",
                              (10, 30), cv2.FONT_HERSHEY_SIMPLEX,
                              0.8, (0, 165, 255), 2)
                
                for (x, y, w, h) in result['faces']:
                    cv2.rectangle(display_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                cv2.imshow("Security Monitor", display_frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            cap.release()
            cv2.destroyAllWindows()


# Run the monitor
if __name__ == "__main__":
    monitor = SecurityMonitor()
    monitor.run()

═══════════════════════════════════════════════════════════════════════════════

14. DATABASE INTEGRATION (Optional)
─────────────────────────────────────────────────────────────────────────────

from advanced_features import DatabaseLogger
from detection_engine import FrameAnalyzer

# Initialize database
db_logger = DatabaseLogger("security_events.db")
analyzer = FrameAnalyzer()

# ... in your processing loop ...

result = analyzer.analyze_frame(frame)

if result['threat_level'] > 0:
    # Log to database
    db_logger.log_event(
        event_type="MOTION" if result['threat_level'] == 1 else "FACE",
        severity="WARNING",
        details=f"Detected {len(result['faces'])} face(s)",
        image_path="captures/image.jpg"
    )

# Retrieve events from last 24 hours
events = db_logger.get_events(days=1)
for event in events:
    print(event)

═══════════════════════════════════════════════════════════════════════════════

15. CUSTOM CONFIGURATION
─────────────────────────────────────────────────────────────────────────────

# You can customize configuration by creating a custom config file
# or by modifying settings at runtime

# Option 1: Modify config.py
# Edit the values in config.py before running

# Option 2: Runtime configuration
from detection_engine import MotionDetector

motion_detector = MotionDetector(threshold=300)
motion_detector.set_threshold(600)  # Increase sensitivity

# Option 3: Settings JSON
import json

settings = {
    'sensitivity': 8,
    'alarm_volume': 0.6,
    'motion_enabled': True,
    'face_detection_enabled': True,
    'night_mode_enabled': True
}

with open('custom_settings.json', 'w') as f:
    json.dump(settings, f)

═══════════════════════════════════════════════════════════════════════════════

16. API REFERENCE
─────────────────────────────────────────────────────────────────────────────

DETECTION ENGINE:

class FrameAnalyzer:
    def analyze_frame(frame, enable_motion=True, enable_face=True, 
                     enable_night_mode=True) -> dict
    
    Returns: {
        'motion_detected': bool,
        'faces': list,  # List of face rectangles
        'threat_level': int,  # 0=safe, 1=motion, 2=face
        'night_mode': bool,
        'processed_frame': np.ndarray,
        'motion_mask': np.ndarray,
        'motion_percentage': float
    }

class MotionDetector:
    def detect_motion(frame) -> (bool, np.ndarray, float)
    def set_threshold(threshold)

class FaceDetector:
    def detect_faces(frame, scale_factor=1.1, min_neighbors=5) -> (list, np.ndarray)
    def detect_eyes(frame, face_roi) -> list

class NightModeProcessor:
    @staticmethod
    def apply_night_mode(frame, brightness=1.5, contrast=2.0) -> np.ndarray
    @staticmethod
    def is_dark_frame(frame, threshold=50) -> bool

ALARM MANAGER:

class AlarmManager:
    def __init__(volume=0.8)
    def play_alarm(duration=3, is_blocking=False)
    def stop_alarm()
    def set_volume(volume)

class NotificationManager:
    def setup_telegram(token, chat_id)
    def send_telegram_alert(message, image_path=None) -> bool
    def send_email_alert(subject, body, recipients, image_path=None) -> bool

class ScreenshotManager:
    @staticmethod
    def capture_frame(frame, save_dir, prefix="intruder") -> str

class EventLogger:
    def __init__(log_file)
    def log_event(event_type, details, severity="INFO")

═══════════════════════════════════════════════════════════════════════════════

17. TROUBLESHOOTING FOR DEVELOPERS
─────────────────────────────────────────────────────────────────────────────

Q: Getting "module not found" error
A: Install all dependencies: pip install -r requirements.txt

Q: Camera not opening in my code
A: Check if camera is already in use. Close other apps and try again.

Q: Face detection not working
A: Ensure lighting is adequate. Adjust detectMultiScale parameters.

Q: Performance issues
A: Reduce frame resolution, disable unnecessary features, use smaller ROI.

Q: Telegram not sending
A: Verify internet connection, token, and chat ID. Check firewall settings.

═══════════════════════════════════════════════════════════════════════════════

18. BEST PRACTICES
─────────────────────────────────────────────────────────────────────────────

1. Always release camera resources
   cap.release()

2. Handle exceptions properly
   try:
       # camera code
   except Exception as e:
       logger.error(f"Camera error: {e}")

3. Use threading for long operations
   thread = threading.Thread(target=process_frame)

4. Monitor performance metrics
   fps = perf_monitor.get_fps()
   if fps < 15:
       # Optimize or reduce resolution

5. Log all events for debugging
   event_logger.log_event("TYPE", "details", "severity")

═══════════════════════════════════════════════════════════════════════════════

For more information, see README.md or visit the project repository.
"""


def print_guide():
    """Print developer guide"""
    print(DEVELOPER_GUIDE)


def save_guide():
    """Save guide to file"""
    try:
        with open("DEVELOPER_GUIDE.md", "w", encoding="utf-8") as f:
            f.write(DEVELOPER_GUIDE)
        print("✓ Developer Guide saved to DEVELOPER_GUIDE.md")
    except Exception as e:
        print(f"✗ Error saving guide: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--save":
        save_guide()
    else:
        print_guide()
