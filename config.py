"""
Configuration file for Smart Intruder Alert System
"""

import cv2
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Storage directories
CAPTURES_DIR = BASE_DIR / "captures"
PHOTOS_DIR = BASE_DIR / "Photos"
VIDEOS_DIR = BASE_DIR / "Videos"
ALERTS_DIR = BASE_DIR / "Alerts"
LOGS_DIR = BASE_DIR / "Logs"
BACKUPS_DIR = BASE_DIR / "Backups"
KNOWN_FACES_DIR = BASE_DIR / "known_faces"
USER_SETTINGS_FILE = BASE_DIR / "user_settings.json"

for folder in [CAPTURES_DIR, PHOTOS_DIR, VIDEOS_DIR, ALERTS_DIR, LOGS_DIR, BACKUPS_DIR, KNOWN_FACES_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# Camera settings
CAMERA_ID = 0
LOCAL_WEBCAM_SOURCES = [0, 1, 2]
IP_CAMERA_URL = "http://192.168.1.5:8080/video"
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
FPS = 20
VIDEO_CODECS = ["XVID", "MJPG", "MP4V"]

# Detection settings
MOTION_THRESHOLD = 500
MOTION_HISTORY = 2
MODEL_CONFIDENCE = 0.35
MODEL_DEVICE = "cpu"
MODEL_NAME = Path("yolov8n.pt") if Path("yolov8n.pt").exists() else "yolov8n"

# Face detection settings
FACE_CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
FACE_SIZE = (120, 120)
FACE_RECOGNITION_THRESHOLD = 3000.0

# Night mode settings
NIGHT_MODE_BRIGHTNESS_THRESHOLD = 50
NIGHT_MODE_CONTRAST = 2.0
NIGHT_MODE_BRIGHTNESS = 1.5

# Alert settings
ALERT_COOLDOWN_SECONDS = 12
ALARM_DURATION = 3
ALARM_VOLUME = 0.8

# Storage warnings
STORAGE_WARNING_PERCENT = 92.0
STORAGE_CRITICAL_PERCENT = 98.0

# Network settings
NETWORK_TEST_URL = "https://www.google.com"
NETWORK_TIMEOUT = 3.0

# Security settings
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"
DEFAULT_PIN = "1234"

# Notification settings
TELEGRAM_BOT_TOKEN = ""
TELEGRAM_CHAT_ID = ""
SEND_TELEGRAM_ALERTS = False
SEND_EMAIL_ALERTS = False

# UI settings
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 820
THEME = "dark"
