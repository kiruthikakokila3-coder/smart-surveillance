"""
Offline AI Surveillance System

Features:
- Laptop webcam and mobile IP webcam source selection
- Local, offline person detection with YOLOv8
- Real-time face recognition using a local database
- Automatic capture when a person enters the view
- Audible alarm for unknown persons
- Local log file and timestamped image storage
- Motion gating and night-mode enhancement for low-end devices
- Simplified offline UI with live camera feed and alerts
"""

import sys
import os
import time
import csv
import sqlite3
import logging
import threading
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path

import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGroupBox,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QCheckBox,
    QFileDialog,
    QMessageBox,
    QComboBox,
    QSizePolicy,
)
from PyQt5.QtCore import Qt, pyqtSignal, QThread, QTimer, QRect
from PyQt5.QtGui import QImage, QPixmap, QPainter, QPen, QColor, QPalette

try:
    from ultralytics import YOLO
    ULTRALYTICS_IMPORT_ERROR = None
except Exception as exc:
    YOLO = None
    ULTRALYTICS_IMPORT_ERROR = exc

import platform
try:
    import face_recognition
except Exception:
    face_recognition = None
from detection_engine import MotionDetector

# -----------------------------------------------------------------------------
# Configuration
# -----------------------------------------------------------------------------

IP_CAMERA_URL = "http://192.168.1.5:8080/video"
LOCAL_WEBCAM_SOURCE = 0
KNOWN_FACES_DIR = Path("known_faces")
MODEL_DEVICE = "cpu"
MODEL_NAME = Path("yolov8n.pt") if Path("yolov8n.pt").exists() else "yolov8n"
MODEL_CONFIDENCE = 0.35
CAPTURE_DIR = Path("captures")
RECORDINGS_DIR = Path("recordings")
KNOWN_FACES_DIR = Path("known_faces")
LOG_DIR = Path("logs")
DATABASE_FILE = LOG_DIR / "surveillance.db"
LOG_FILE = LOG_DIR / "surveillance.log"
SOUNDS_DIR = Path("sounds")
VIDEO_WIDTH = 640
VIDEO_HEIGHT = 480
ALERT_COOLDOWN_SECONDS = 12
VIDEO_SEGMENT_SECONDS = 600
MAX_STORAGE_DAYS = 30

for path in (CAPTURE_DIR, RECORDINGS_DIR, KNOWN_FACES_DIR, LOG_DIR, SOUNDS_DIR):
    path.mkdir(parents=True, exist_ok=True)

EMAIL_SMTP_HOST = "smtp.gmail.com"
EMAIL_SMTP_PORT = 465
EMAIL_SENDER = "youremail@gmail.com"
EMAIL_PASSWORD = "your_email_app_password"
EMAIL_RECIPIENTS = ["recipient@example.com"]

GOOGLE_SERVICE_ACCOUNT_FILE = Path("drive-service-account.json")
GOOGLE_DRIVE_FOLDER_ID = "your_drive_folder_id"

# -----------------------------------------------------------------------------
# Logging
# -----------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler(LOG_FILE, encoding="utf-8"), logging.StreamHandler()]
)
logger = logging.getLogger("pro-surveillance")


class EventLogger:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def log(self, level: str, message: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] [{level}] {message}\n")
        logger.info(f"{level}: {message}")


class LocalCaptureManager:
    def __init__(self, save_dir: Path):
        self.save_dir = save_dir
        self.save_dir.mkdir(parents=True, exist_ok=True)

    def save_frame(self, frame: np.ndarray, prefix: str = "alert") -> Path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self.save_dir / f"{prefix}_{timestamp}.jpg"
        cv2.imwrite(str(path), frame)
        logger.info(f"Saved capture: {path}")
        return path


class AttendanceDatabase:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._create_tables()
        self._lock = threading.Lock()

    def _create_tables(self):
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS entries (
                    id INTEGER PRIMARY KEY,
                    person_name TEXT,
                    first_seen TEXT,
                    last_seen TEXT,
                    duration_seconds REAL,
                    known INTEGER,
                    notes TEXT
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY,
                    event_time TEXT,
                    event_type TEXT,
                    description TEXT
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS recordings (
                    id INTEGER PRIMARY KEY,
                    start_time TEXT,
                    end_time TEXT,
                    path TEXT,
                    recording_type TEXT
                )
                """
            )

    def log_entry(self, person_name: str, known: bool, first_seen: datetime, notes: str = ""):
        with self._lock:
            self.conn.execute(
                "INSERT INTO entries (person_name, first_seen, last_seen, duration_seconds, known, notes) VALUES (?, ?, ?, ?, ?, ?)",
                (person_name, first_seen.isoformat(), first_seen.isoformat(), 0.0, int(known), notes),
            )
            self.conn.commit()

    def update_entry(self, person_name: str, last_seen: datetime, duration_seconds: float):
        with self._lock:
            self.conn.execute(
                "UPDATE entries SET last_seen = ?, duration_seconds = ? WHERE person_name = ? AND duration_seconds = 0.0",
                (last_seen.isoformat(), duration_seconds, person_name),
            )
            self.conn.commit()

    def log_event(self, event_type: str, description: str):
        with self._lock:
            self.conn.execute(
                "INSERT INTO events (event_time, event_type, description) VALUES (?, ?, ?)",
                (datetime.now().isoformat(), event_type, description),
            )
            self.conn.commit()

    def record_video_file(self, path: Path, start_time: datetime, end_time: datetime, recording_type: str):
        with self._lock:
            self.conn.execute(
                "INSERT INTO recordings (start_time, end_time, path, recording_type) VALUES (?, ?, ?, ?)",
                (start_time.isoformat(), end_time.isoformat(), str(path), recording_type),
            )
            self.conn.commit()

    def export_entries_csv(self, csv_path: Path):
        with self._lock:
            cursor = self.conn.execute("SELECT person_name, first_seen, last_seen, duration_seconds, known, notes FROM entries")
            rows = cursor.fetchall()
        with open(csv_path, "w", newline='', encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Person", "First Seen", "Last Seen", "Duration (s)", "Known", "Notes"])
            for row in rows:
                writer.writerow(row)

    def export_events_csv(self, csv_path: Path):
        with self._lock:
            cursor = self.conn.execute("SELECT event_time, event_type, description FROM events")
            rows = cursor.fetchall()
        with open(csv_path, "w", newline='', encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["Event Time", "Type", "Description"])
            for row in rows:
                writer.writerow(row)


class RecordingManager:
    def __init__(self, base_dir: Path, segment_seconds: int = VIDEO_SEGMENT_SECONDS):
        self.base_dir = base_dir
        self.segment_seconds = segment_seconds
        self.writer = None
        self.current_file = None
        self.current_start_time = None
        self.segment_start = 0.0
        self.queue = deque()
        self.lock = threading.Lock()
        self.event = threading.Event()
        self.thread = None
        self.running = False
        self.width = VIDEO_WIDTH
        self.height = VIDEO_HEIGHT
        self.fps = 20.0

    def start(self, width: int, height: int, fps: float = 20.0):
        self.width = width
        self.height = height
        self.fps = fps
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.running = True
        self.thread = threading.Thread(target=self._writer_loop, daemon=True)
        self.thread.start()
        self._rotate_writer()

    def stop(self):
        self.running = False
        self.event.set()
        if self.thread is not None:
            self.thread.join(timeout=3)
        self._close_writer()

    def push_frame(self, frame: np.ndarray):
        if not self.running:
            return
        with self.lock:
            if len(self.queue) < 200:
                self.queue.append(frame.copy())
        self.event.set()

    def _writer_loop(self):
        while self.running or self.queue:
            self.event.wait(1.0)
            self.event.clear()
            while True:
                with self.lock:
                    if not self.queue:
                        break
                    frame = self.queue.popleft()
                self._write_frame(frame)

    def _rotate_writer(self):
        self._close_writer()
        timestamp = datetime.now()
        folder = self.base_dir / timestamp.strftime("%Y-%m-%d")
        folder.mkdir(parents=True, exist_ok=True)
        file_path = folder / f"recording_{timestamp.strftime('%H%M%S')}.mp4"
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        self.writer = cv2.VideoWriter(str(file_path), fourcc, self.fps, (self.width, self.height))
        self.current_file = file_path
        self.current_start_time = timestamp
        self.segment_start = time.time()
        logger.info(f"Started recording: {file_path}")

    def _write_frame(self, frame: np.ndarray):
        if self.writer is None:
            return
        if time.time() - self.segment_start >= self.segment_seconds:
            self._rotate_writer()
        self.writer.write(frame)

    def _close_writer(self):
        if self.writer is not None:
            self.writer.release()
            self.writer = None
            logger.info(f"Stopped recording: {self.current_file}")


class PersonTrack:
    def __init__(self, name: str, known: bool, bbox: tuple, timestamp: float):
        self.name = name
        self.known = known
        self.bbox = bbox
        self.first_seen = timestamp
        self.last_seen = timestamp

    @property
    def duration(self) -> float:
        return self.last_seen - self.first_seen

    def update(self, bbox: tuple, timestamp: float):
        self.bbox = bbox
        self.last_seen = timestamp

    def is_stale(self, timestamp: float, max_inactive_seconds: float) -> bool:
        return timestamp - self.last_seen > max_inactive_seconds


class PersonTracker:
    def __init__(self, max_inactive_seconds: float = 4.0):
        self.tracks = []
        self.max_inactive_seconds = max_inactive_seconds
        self.next_unknown_id = 1

    def _bbox_iou(self, a: tuple, b: tuple) -> float:
        ax1, ay1, ax2, ay2 = a
        bx1, by1, bx2, by2 = b
        inter_x1, inter_y1 = max(ax1, bx1), max(ay1, by1)
        inter_x2, inter_y2 = min(ax2, bx2), min(ay2, by2)
        if inter_x2 < inter_x1 or inter_y2 < inter_y1:
            return 0.0
        inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
        area_a = (ax2 - ax1) * (ay2 - ay1)
        area_b = (bx2 - bx1) * (by2 - by1)
        return inter_area / float(area_a + area_b - inter_area + 1e-6)

    def update_tracks(self, face_results: list, timestamp: float):
        new_entries = []
        updated_track_names = set()
        for face in face_results:
            name = face.get("name", "Unknown Person")
            known = face.get("known", False)
            bbox = tuple(face["bbox"])
            matched = None
            if known:
                for track in self.tracks:
                    if track.name == name:
                        matched = track
                        break
            else:
                best = None
                best_iou = 0.0
                for track in self.tracks:
                    if not track.known:
                        iou = self._bbox_iou(track.bbox, bbox)
                        if iou > best_iou:
                            best_iou = iou
                            best = track
                if best_iou > 0.3:
                    matched = best
            if matched is not None:
                matched.update(bbox, timestamp)
                updated_track_names.add(matched.name)
            else:
                if known:
                    new_name = name
                else:
                    new_name = f"Unknown {self.next_unknown_id}"
                    self.next_unknown_id += 1
                track = PersonTrack(new_name, known, bbox, timestamp)
                self.tracks.append(track)
                new_entries.append(track)
                updated_track_names.add(track.name)

        stale_tracks = []
        for track in self.tracks[:]:
            if track.name not in updated_track_names and track.is_stale(timestamp, self.max_inactive_seconds):
                stale_tracks.append(track)
                self.tracks.remove(track)

        return new_entries, stale_tracks

    def active_counts(self):
        known = sum(1 for track in self.tracks if track.known)
        unknown = sum(1 for track in self.tracks if not track.known)
        return known, unknown

    def active_people(self):
        return self.tracks[:]


class YoloPersonDetector:
    def __init__(self, model_name: str = MODEL_NAME, confidence: float = MODEL_CONFIDENCE, device: str = MODEL_DEVICE):
        try:
            if YOLO is None:
                from ultralytics import YOLO as LazyYOLO
            else:
                LazyYOLO = YOLO
        except Exception as exc:
            raise RuntimeError(f"Failed to import ultralytics YOLO: {exc}") from exc

        self.model = LazyYOLO(str(model_name))
        self.confidence = confidence
        self.person_class = 0

    def detect(self, frame: np.ndarray) -> list:
        results = self.model(frame, conf=self.confidence, classes=[self.person_class], verbose=False)
        detections = []
        if not results:
            return detections

        result = results[0]
        boxes = result.boxes
        if boxes is None:
            return detections

        xyxy = boxes.xyxy.cpu().numpy()
        confs = boxes.conf.cpu().numpy()
        classes = boxes.cls.cpu().numpy().astype(int)
        for bbox, conf, cls_idx in zip(xyxy, confs, classes):
            if cls_idx != self.person_class:
                continue
            x1, y1, x2, y2 = bbox.astype(int)
            detections.append({
                "bbox": (x1, y1, x2, y2),
                "confidence": float(conf),
                "label": "Person",
            })
        return detections


class OpenCVPersonDetector:
    def __init__(self, scale: float = 1.05, win_stride=(8, 8), padding=(8, 8), threshold: float = 0.5):
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        self.scale = scale
        self.win_stride = win_stride
        self.padding = padding
        self.threshold = threshold

    def detect(self, frame: np.ndarray) -> list:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rects, weights = self.hog.detectMultiScale(gray, winStride=self.win_stride, padding=self.padding, scale=self.scale)
        detections = []
        for bbox, weight in zip(rects, weights):
            x, y, w, h = bbox
            conf = float(weight[0]) if hasattr(weight, "shape") else float(weight)
            detections.append({
                "bbox": (int(x), int(y), int(x + w), int(y + h)),
                "confidence": conf,
                "label": "Person",
            })
        return detections


class FaceRecognitionEngine:
    def __init__(self, known_faces_dir: Path, threshold: float = 0.55):
        self.known_faces_dir = known_faces_dir
        self.threshold = threshold
        self.face_recognition_available = face_recognition is not None
        self.known_encodings = []
        self.labels = []
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self._load_known_faces()

    def _load_known_faces(self):
        if not self.known_faces_dir.exists():
            return

        image_paths = sorted(self.known_faces_dir.rglob("*.jpg")) + sorted(self.known_faces_dir.rglob("*.png"))
        for image_path in image_paths:
            label = image_path.parent.name if image_path.parent != self.known_faces_dir else image_path.stem
            try:
                if self.face_recognition_available:
                    image = face_recognition.load_image_file(str(image_path))
                    encodings = face_recognition.face_encodings(image)
                    if not encodings:
                        continue
                    self.known_encodings.append(encodings[0])
                    self.labels.append(label)
                else:
                    image = cv2.imread(str(image_path))
                    if image is None:
                        continue
                    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
                    face = self._extract_face(gray)
                    if face is None:
                        continue
                    descriptor = self._normalize_face(face)
                    self.known_encodings.append(descriptor)
                    self.labels.append(label)
            except Exception:
                continue

    def _extract_face(self, gray: np.ndarray) -> np.ndarray:
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50))
        if len(faces) == 0:
            return None
        x, y, w, h = max(faces, key=lambda rect: rect[2] * rect[3])
        face = gray[y : y + h, x : x + w]
        return cv2.resize(face, (100, 100))

    def _normalize_face(self, face: np.ndarray) -> np.ndarray:
        face = cv2.equalizeHist(face)
        face = face.astype(np.float32) / 255.0
        return cv2.resize(face, (100, 100))

    def recognize(self, frame: np.ndarray) -> list:
        results = []
        if self.face_recognition_available:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = face_recognition.face_locations(rgb, model="hog")
            encodings = face_recognition.face_encodings(rgb, face_locations)
            for loc, encoding in zip(face_locations, encodings):
                top, right, bottom, left = loc
                name = "Unknown Person"
                known = False
                confidence = None
                if self.known_encodings:
                    distances = face_recognition.face_distance(self.known_encodings, encoding)
                    best_idx = int(np.argmin(distances))
                    best_score = float(distances[best_idx])
                    confidence = best_score
                    if best_score <= self.threshold:
                        known = True
                        name = f"Known Person ({self.labels[best_idx]})"
                results.append({
                    "bbox": (left, top, right, bottom),
                    "name": name,
                    "known": known,
                    "confidence": confidence,
                })
            return results

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
        for (x, y, w, h) in faces:
            face = gray[y : y + h, x : x + w]
            face = cv2.resize(face, (100, 100))
            descriptor = self._normalize_face(face)
            name = "Unknown Person"
            known = False
            confidence = None
            if self.known_encodings:
                distances = [float(np.mean((descriptor - known_face) ** 2)) for known_face in self.known_encodings]
                best_idx = int(np.argmin(distances))
                best_score = distances[best_idx]
                confidence = best_score
                if best_score < 0.35:
                    known = True
                    name = f"Known Person ({self.labels[best_idx]})"
            results.append({
                "bbox": (x, y, x + w, y + h),
                "name": name,
                "known": known,
                "confidence": confidence,
            })
        return results


class VideoCaptureThread(QThread):
    frame_ready = pyqtSignal(np.ndarray)
    error = pyqtSignal(str)
    status = pyqtSignal(str)

    def __init__(self, source, width: int = VIDEO_WIDTH, height: int = VIDEO_HEIGHT):
        super().__init__()
        self.sources = source if isinstance(source, (list, tuple)) else [source]
        self.width = width
        self.height = height
        self.running = False
        self.cap = None
        self.current_source = None
        self.failed_attempts = 0

    def _open_source(self, source):
        self.cleanup()
        self.current_source = source
        try:
            self.cap = cv2.VideoCapture(source)
        except Exception:
            self.cap = cv2.VideoCapture(source)

        if not self.cap.isOpened():
            return False

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_FPS, 20)
        try:
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 2)
        except Exception:
            pass

        self.status.emit(f"Connected to {source}")
        return True

    def run(self):
        self.running = True
        source_index = 0
        while self.running:
            source = self.sources[source_index]
            if self.cap is None or not self.cap.isOpened():
                if not self._open_source(source):
                    source_index = (source_index + 1) % len(self.sources)
                    self.failed_attempts += 1
                    if self.failed_attempts >= len(self.sources):
                        self.error.emit("All configured camera sources failed. Retrying in 3 seconds.")
                        self.failed_attempts = 0
                        self.msleep(3000)
                    else:
                        self.status.emit("Retrying next camera source...")
                        self.msleep(1000)
                    continue
                self.failed_attempts = 0

            ret, frame = self.cap.read()
            if not self.running:
                break
            if not ret or frame is None:
                self.status.emit(f"Lost feed from {self.current_source}. Reconnecting...")
                self.cleanup()
                self.msleep(1500)
                continue

            self.frame_ready.emit(frame)
            self.msleep(30)

        self.cleanup()

    def stop(self):
        self.running = False
        self.wait(1000)
        self.cleanup()

    def cleanup(self):
        if self.cap is not None:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None


class VideoFeedLabel(QLabel):
    roi_changed = pyqtSignal(object)

    def __init__(self):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(560, 360)
        self.setStyleSheet("background-color: #000000; border: 2px solid #333333; border-radius: 8px;")
        self.setAlignment(Qt.AlignCenter)
        self.roi = None
        self.drag_start = None
        self.drag_end = None

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_start = event.pos()
            self.drag_end = event.pos()
            self.update()

    def mouseMoveEvent(self, event):
        if self.drag_start is not None:
            self.drag_end = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.drag_start is not None and self.drag_end is not None:
            rect = QRect(self.drag_start, self.drag_end).normalized()
            if rect.width() > 15 and rect.height() > 15:
                self.roi = (rect.left(), rect.top(), rect.width(), rect.height())
                self.roi_changed.emit(self.roi)
            else:
                self.roi = None
                self.roi_changed.emit(None)
            self.drag_start = None
            self.drag_end = None
            self.update()

    def clear_roi(self):
        self.roi = None
        self.roi_changed.emit(None)
        self.update()

    def get_roi(self, frame_width: int, frame_height: int):
        if self.roi is None or self.pixmap() is None:
            return None
        pixmap = self.pixmap()
        if pixmap.isNull():
            return None

        widget_w = self.width()
        widget_h = self.height()
        pix_w = pixmap.width()
        pix_h = pixmap.height()
        x_offset = max((widget_w - pix_w) // 2, 0)
        y_offset = max((widget_h - pix_h) // 2, 0)

        x1, y1, w, h = self.roi
        x1 = x1 - x_offset
        y1 = y1 - y_offset
        x1 = max(0, min(x1, pix_w))
        y1 = max(0, min(y1, pix_h))
        x2 = max(0, min(x1 + w, pix_w))
        y2 = max(0, min(y1 + h, pix_h))
        if x2 <= x1 or y2 <= y1:
            return None

        scale_x = frame_width / pix_w
        scale_y = frame_height / pix_h
        return (
            int(x1 * scale_x),
            int(y1 * scale_y),
            int((x2 - x1) * scale_x),
            int((y2 - y1) * scale_y),
        )

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        if self.roi is not None:
            pen = QPen(QColor(0, 255, 0), 2)
            painter.setPen(pen)
            painter.drawRect(QRect(*self.roi))

        if self.drag_start is not None and self.drag_end is not None:
            pen = QPen(QColor(255, 215, 0), 2, Qt.DashLine)
            painter.setPen(pen)
            painter.drawRect(QRect(self.drag_start, self.drag_end).normalized())


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PRO AI Surveillance System")
        self.setGeometry(80, 80, 1400, 820)
        self.setMinimumSize(1100, 700)

        self.camera_url = IP_CAMERA_URL
        self.current_camera_source = "Laptop Webcam"
        self.camera_selection = LOCAL_WEBCAM_SOURCE
        self.video_width = VIDEO_WIDTH
        self.video_height = VIDEO_HEIGHT
        self.video_thread = None
        self.detector = None
        self.detector_type = "Unknown"
        self.face_engine = FaceRecognitionEngine(KNOWN_FACES_DIR)
        self.motion_detector = MotionDetector()
        self.db = AttendanceDatabase(DATABASE_FILE)
        self.recording_manager = RecordingManager(RECORDINGS_DIR)
        self.person_tracker = PersonTracker()
        self.last_frame = None
        self.logger = EventLogger(LOG_FILE)
        self.capture_manager = LocalCaptureManager(CAPTURE_DIR)

        self.recording_enabled = False
        self.recording_start_time = None
        self.recording_end_time = None
        self.known_person_count = 0
        self.unknown_person_count = 0
        self.last_alert_time = datetime.min
        self.last_person_seen_time = None
        self.person_exit_timeout_seconds = 2.5
        self.alert_enabled = True
        self.auto_screenshot = True
        self.enable_motion_gating = True
        self.night_mode_enabled = True
        self.use_roi = False
        self.current_roi = None
        self.person_alerts = 0
        self.last_person_present = False
        self.frame_count = 0
        self.detection_frame_interval = 6
        self.monitor_start = None
        self.fps = 0.0
        self.last_fps_timestamp = None
        self.zoom_level = 1.0

        self.init_detector()
        self.init_ui()
        self.init_timers()

    def init_detector(self):
        try:
            self.detector = YoloPersonDetector(model_name=str(MODEL_NAME), confidence=MODEL_CONFIDENCE, device=MODEL_DEVICE)
            logger.info("YOLOv8 person detector loaded")
            self.detector_type = "YOLOv8"
        except Exception as exc:
            if 'ULTRALYTICS_IMPORT_ERROR' in globals() and globals().get('ULTRALYTICS_IMPORT_ERROR') is not None:
                exc = globals().get('ULTRALYTICS_IMPORT_ERROR')
            logger.warning(f"YOLO unavailable, falling back to OpenCV HOG detector: {exc}")
            self.detector = OpenCVPersonDetector()
            self.detector_type = "OpenCV HOG"
            QMessageBox.warning(self, "YOLO Fallback", f"YOLO model is unavailable, falling back to OpenCV person detection. Error: {exc}")

        if self.face_engine.known_encodings:
            logger.info(f"Loaded {len(self.face_engine.labels)} known face templates")
        else:
            logger.info("Face recognition enabled, but no known faces were found.")

    def init_ui(self):
        self.apply_dark_palette()

        root_widget = QWidget()
        self.setCentralWidget(root_widget)
        main_layout = QHBoxLayout(root_widget)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(14)

        left_panel = QVBoxLayout()
        left_panel.setSpacing(12)

        self.video_label = VideoFeedLabel()
        self.video_label.roi_changed.connect(self.on_roi_changed)
        left_panel.addWidget(self.video_label, 5)

        note_label = QLabel("Draw a danger zone with the mouse or use the control panel to clear it.")
        note_label.setStyleSheet("color: #cccccc; margin-bottom: 10px;")
        left_panel.addWidget(note_label)

        self.status_label = QLabel("Status: Idle")
        self.status_label.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 14px;")
        left_panel.addWidget(self.status_label)

        stats_group = QGroupBox("Live Surveillance Statistics")
        stats_group.setStyleSheet("QGroupBox { color: #ffffff; border: 1px solid #444444; margin-top: 10px; }")
        stats_layout = QVBoxLayout(stats_group)
        self.stats_fps = QLabel("FPS: 0.0")
        self.stats_persons = QLabel("Persons detected: 0")
        self.stats_known_persons = QLabel("Known persons: 0")
        self.stats_unknown_persons = QLabel("Unknown persons: 0")
        self.stats_motion = QLabel("Motion: No")
        self.stats_alerts = QLabel("Alerts: 0")
        self.stats_recording_status = QLabel("Recording status: Stopped")
        self.stats_camera_status = QLabel("Camera status: Idle")
        self.stats_camera_source = QLabel("Current source: Laptop Webcam")
        self.stats_detector_type = QLabel(f"Detector: {self.detector_type}")
        self.stats_uptime = QLabel("Uptime: 00:00:00")
        for label in [
            self.stats_fps,
            self.stats_persons,
            self.stats_known_persons,
            self.stats_unknown_persons,
            self.stats_motion,
            self.stats_alerts,
            self.stats_recording_status,
            self.stats_camera_status,
            self.stats_camera_source,
            self.stats_detector_type,
            self.stats_uptime,
        ]:
            label.setStyleSheet("color: #dddddd; font-size: 13px;")
            stats_layout.addWidget(label)
        left_panel.addWidget(stats_group, 2)
        left_panel.addStretch()

        main_layout.addLayout(left_panel, 3)

        right_panel = QVBoxLayout()
        right_panel.setSpacing(12)
        right_panel.addWidget(self.create_camera_panel())
        right_panel.addWidget(self.create_control_panel())
        right_panel.addWidget(self.create_settings_panel())
        right_panel.addWidget(self.create_notification_panel(), 2)
        right_panel.addStretch()

        main_layout.addLayout(right_panel, 1)

    def apply_dark_palette(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor(18, 18, 18))
        palette.setColor(QPalette.WindowText, QColor(235, 235, 235))
        palette.setColor(QPalette.Base, QColor(28, 28, 28))
        palette.setColor(QPalette.AlternateBase, QColor(38, 38, 38))
        palette.setColor(QPalette.ToolTipBase, QColor(235, 235, 235))
        palette.setColor(QPalette.ToolTipText, QColor(235, 235, 235))
        palette.setColor(QPalette.Text, QColor(235, 235, 235))
        palette.setColor(QPalette.Button, QColor(48, 48, 48))
        palette.setColor(QPalette.ButtonText, QColor(235, 235, 235))
        palette.setColor(QPalette.Highlight, QColor(0, 120, 215))
        palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
        QApplication.setPalette(palette)

    def create_camera_panel(self) -> QWidget:
        panel = QGroupBox("Camera Source")
        panel.setStyleSheet("QGroupBox { color: #ffffff; border: 1px solid #444444; }")
        layout = QFormLayout(panel)

        self.source_combo = QComboBox()
        self.source_combo.addItems(["Laptop Webcam", "Mobile IP Webcam"])
        self.source_combo.currentIndexChanged.connect(self.on_source_combo_changed)
        layout.addRow("Select source:", self.source_combo)

        self.camera_url_input = QLineEdit(self.camera_url)
        self.camera_url_input.setPlaceholderText("http://192.168.0.2:8080/video")
        self.camera_url_input.setEnabled(False)
        layout.addRow("IP webcam URL:", self.camera_url_input)

        self.resolution_combo = QComboBox()
        self.resolution_combo.addItems(["640x480", "1280x720", "1920x1080"])
        self.resolution_combo.setCurrentIndex(0)
        self.resolution_combo.currentIndexChanged.connect(self.on_resolution_changed)
        layout.addRow("Resolution:", self.resolution_combo)

        self.fullscreen_button = QPushButton("Enter Fullscreen")
        self.fullscreen_button.clicked.connect(self.toggle_fullscreen)
        layout.addRow(self.fullscreen_button)

        zoom_layout = QHBoxLayout()
        self.zoom_out_button = QPushButton("- Zoom")
        self.zoom_out_button.clicked.connect(self.zoom_out)
        self.zoom_in_button = QPushButton("+ Zoom")
        self.zoom_in_button.clicked.connect(self.zoom_in)
        self.fit_button = QPushButton("Fit to Window")
        self.fit_button.clicked.connect(self.reset_zoom)
        zoom_layout.addWidget(self.zoom_out_button)
        zoom_layout.addWidget(self.zoom_in_button)
        zoom_layout.addWidget(self.fit_button)
        layout.addRow(zoom_layout)

        return panel

    def create_control_panel(self) -> QWidget:
        panel = QGroupBox("System Controls")
        panel.setStyleSheet("QGroupBox { color: #ffffff; border: 1px solid #444444; }")
        layout = QVBoxLayout(panel)

        self.start_button = QPushButton("▶ START MONITORING")
        self.start_button.setStyleSheet("background-color: #0078d7; color: white; padding: 12px;")
        self.start_button.clicked.connect(self.start_monitoring)
        layout.addWidget(self.start_button)

        self.stop_button = QPushButton("⏹ STOP MONITORING")
        self.stop_button.setEnabled(False)
        self.stop_button.setStyleSheet("background-color: #d32f2f; color: white; padding: 12px;")
        self.stop_button.clicked.connect(self.stop_monitoring)
        layout.addWidget(self.stop_button)

        self.roi_button = QPushButton("✎ Clear ROI Zone")
        self.roi_button.setStyleSheet("background-color: #444444; color: white; padding: 10px;")
        self.roi_button.clicked.connect(self.clear_roi)
        layout.addWidget(self.roi_button)

        self.screenshot_button = QPushButton("📷 Capture Screenshot")
        self.screenshot_button.setStyleSheet("background-color: #555555; color: white; padding: 10px;")
        self.screenshot_button.clicked.connect(self.capture_manual_screenshot)
        layout.addWidget(self.screenshot_button)

        self.open_folder_button = QPushButton("📁 Open Captures Folder")
        self.open_folder_button.clicked.connect(self.open_capture_folder)
        layout.addWidget(self.open_folder_button)

        self.open_recordings_button = QPushButton("🎥 Open Recordings Folder")
        self.open_recordings_button.clicked.connect(self.open_recordings_folder)
        layout.addWidget(self.open_recordings_button)

        self.export_logs_button = QPushButton("🗂 Export Logs")
        self.export_logs_button.clicked.connect(self.export_logs)
        layout.addWidget(self.export_logs_button)

        return panel

    def create_settings_panel(self) -> QWidget:
        panel = QGroupBox("PRO Settings")
        panel.setStyleSheet("QGroupBox { color: #ffffff; border: 1px solid #444444; }")
        layout = QVBoxLayout(panel)

        self.alarm_checkbox = QCheckBox("Enable local alarm sound")
        self.alarm_checkbox.setChecked(True)
        self.alarm_checkbox.stateChanged.connect(self.toggle_alarm)
        layout.addWidget(self.alarm_checkbox)

        self.auto_screenshot_checkbox = QCheckBox("Auto screenshot on alert")
        self.auto_screenshot_checkbox.setChecked(True)
        self.auto_screenshot_checkbox.stateChanged.connect(self.toggle_screenshot)
        layout.addWidget(self.auto_screenshot_checkbox)

        self.motion_checkbox = QCheckBox("Enable motion gating")
        self.motion_checkbox.setChecked(True)
        self.motion_checkbox.stateChanged.connect(self.toggle_motion)
        layout.addWidget(self.motion_checkbox)

        self.night_mode_checkbox = QCheckBox("Enable night mode")
        self.night_mode_checkbox.setChecked(True)
        self.night_mode_checkbox.stateChanged.connect(self.toggle_night_mode)
        layout.addWidget(self.night_mode_checkbox)

        name_layout = QHBoxLayout()
        self.register_name_input = QLineEdit()
        self.register_name_input.setPlaceholderText("Enter name for known person")
        self.register_button = QPushButton("Register Known Person")
        self.register_button.clicked.connect(self.register_known_person)
        name_layout.addWidget(self.register_name_input)
        name_layout.addWidget(self.register_button)
        layout.addLayout(name_layout)

        return panel

    def create_notification_panel(self) -> QWidget:
        panel = QGroupBox("Event Notifications")
        panel.setStyleSheet("QGroupBox { color: #ffffff; border: 1px solid #444444; }")
        layout = QVBoxLayout(panel)
        self.notifications_text = QTextEdit()
        self.notifications_text.setReadOnly(True)
        self.notifications_text.setStyleSheet("background-color: #111111; color: #ffffff;")
        layout.addWidget(self.notifications_text)
        return panel

    def init_timers(self):
        self.stats_timer = QTimer(self)
        self.stats_timer.timeout.connect(self.update_stats)
        self.stats_timer.start(1000)

    def log_notification(self, message: str):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.notifications_text.append(f"[{timestamp}] {message}")
        self.logger.log("INFO", message)

    def on_source_combo_changed(self):
        using_ip = self.source_combo.currentText() == "Mobile IP Webcam"
        self.camera_url_input.setEnabled(using_ip)

    def on_resolution_changed(self):
        text = self.resolution_combo.currentText()
        if "x" in text:
            width, height = text.split("x")
            self.video_width = int(width)
            self.video_height = int(height)
            self.log_notification(f"Video resolution set to {self.video_width}x{self.video_height}")

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
            self.fullscreen_button.setText("Enter Fullscreen")
            self.log_notification("Exited fullscreen mode")
        else:
            self.showFullScreen()
            self.fullscreen_button.setText("Exit Fullscreen")
            self.log_notification("Entered fullscreen mode")

    def zoom_in(self):
        self.zoom_level = min(3.0, self.zoom_level + 0.2)
        self.log_notification(f"Zoom set to {int(self.zoom_level * 100)}%")

    def zoom_out(self):
        self.zoom_level = max(1.0, self.zoom_level - 0.2)
        self.log_notification(f"Zoom set to {int(self.zoom_level * 100)}%")

    def reset_zoom(self):
        self.zoom_level = 1.0
        self.log_notification("Reset zoom to fit-to-window")

    def update_camera_source(self):
        source_type = self.source_combo.currentText()
        if source_type == "Laptop Webcam":
            self.camera_selection = LOCAL_WEBCAM_SOURCE
            self.current_camera_source = "Laptop Webcam"
        else:
            self.camera_url = self.camera_url_input.text().strip()
            if not self.camera_url:
                raise ValueError("Mobile IP Webcam URL must be provided.")
            self.camera_selection = self.camera_url
            self.current_camera_source = "Mobile IP Webcam"
        self.stats_camera_source.setText(f"Current source: {self.current_camera_source}")
        self.log_notification(f"Camera source selected: {self.current_camera_source}")

    def toggle_alarm(self, state):
        self.alert_enabled = bool(state)
        self.log_notification(f"Local alarm {'enabled' if self.alert_enabled else 'disabled'}")

    def toggle_screenshot(self, state):
        self.auto_screenshot = bool(state)
        self.log_notification(f"Auto screenshot {'enabled' if self.auto_screenshot else 'disabled'}")

    def toggle_motion(self, state):
        self.enable_motion_gating = bool(state)
        self.log_notification(f"Motion gating {'enabled' if self.enable_motion_gating else 'disabled'}")

    def toggle_night_mode(self, state):
        self.night_mode_enabled = bool(state)
        self.log_notification(f"Night mode {'enabled' if self.night_mode_enabled else 'disabled'}")

    def register_known_person(self):
        if self.last_frame is None:
            QMessageBox.warning(self, "Register Person", "No current frame available to register.")
            return

        person_name = self.register_name_input.text().strip()
        if not person_name:
            QMessageBox.warning(self, "Register Person", "Please enter a name for the known person.")
            return

        face_rectangle = None
        if self.face_engine.face_recognition_available:
            rgb = cv2.cvtColor(self.last_frame, cv2.COLOR_BGR2RGB)
            detections = face_recognition.face_locations(rgb, model="hog")
            if detections:
                top, right, bottom, left = detections[0]
                face_rectangle = (left, top, right - left, bottom - top)
        if face_rectangle is None:
            gray = cv2.cvtColor(self.last_frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_engine.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
            if len(faces) > 0:
                face_rectangle = max(faces, key=lambda rect: rect[2] * rect[3])

        if face_rectangle is None:
            QMessageBox.warning(self, "Register Person", "No face detected in the current frame.")
            return

        x, y, w, h = face_rectangle
        face_crop = self.last_frame[y : y + h, x : x + w]
        person_dir = KNOWN_FACES_DIR / person_name
        person_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        saved_path = person_dir / f"{person_name}_{timestamp}.jpg"
        cv2.imwrite(str(saved_path), face_crop)
        self.face_engine = FaceRecognitionEngine(KNOWN_FACES_DIR)
        self.log_notification(f"Registered known person: {person_name}")

    def start_monitoring(self):
        if self.detector is None:
            self.log_notification("Cannot start without YOLO model")
            return

        try:
            self.update_camera_source()
        except ValueError as exc:
            QMessageBox.warning(self, "Camera Source Error", str(exc))
            return

        self.cleanup_old_recordings()
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.monitor_start = datetime.now()
        self.frame_count = 0
        self.person_alerts = 0
        self.known_person_count = 0
        self.unknown_person_count = 0
        self.last_frame = None
        self.recording_start_time = datetime.now()
        self.recording_enabled = True
        self.status_label.setText("Status: Starting monitoring...")
        self.stats_camera_status.setText("Camera status: Connecting")
        self.stats_camera_source.setText(f"Current source: {self.current_camera_source}")
        self.stats_recording_status.setText("Recording status: ON")

        sources = [self.camera_selection]
        if self.camera_selection == LOCAL_WEBCAM_SOURCE and self.camera_url:
            sources.append(self.camera_url)
        elif self.camera_selection != LOCAL_WEBCAM_SOURCE:
            sources = [self.camera_selection]
            if LOCAL_WEBCAM_SOURCE not in sources:
                sources.append(LOCAL_WEBCAM_SOURCE)

        self.video_thread = VideoCaptureThread(sources, width=self.video_width, height=self.video_height)
        self.video_thread.frame_ready.connect(self.on_frame)
        self.video_thread.error.connect(self.on_camera_error)
        self.video_thread.status.connect(self.on_camera_status)
        self.video_thread.start()
        self.recording_manager.start(self.video_width, self.video_height, fps=20.0)
        self.db.log_event("MonitoringStarted", f"Started monitoring with sources: {sources}")
        self.log_notification(f"Monitoring started with sources: {sources}")

    def stop_monitoring(self):
        if self.video_thread:
            self.video_thread.stop()
            self.video_thread = None

        if self.recording_enabled:
            self.recording_manager.stop()
            if self.recording_manager.current_file and self.recording_start_time:
                self.db.record_video_file(
                    self.recording_manager.current_file,
                    self.recording_start_time,
                    datetime.now(),
                    "continuous",
                )
            self.recording_enabled = False
            self.stats_recording_status.setText("Recording status: Stopped")

        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText("Status: Stopped")
        self.stats_camera_status.setText("Camera status: Stopped")
        self.db.log_event("MonitoringStopped", "Stopped monitoring")
        self.log_notification("Monitoring stopped")

    def on_camera_error(self, message: str):
        self.log_notification(f"Camera error: {message}")
        self.stats_camera_status.setText("Camera status: Error")
        if "Retrying" not in message:
            QMessageBox.critical(self, "Camera Error", message)

    def on_camera_status(self, message: str):
        self.status_label.setText(f"Status: {message}")
        self.stats_camera_status.setText(f"Camera status: {message}")
        self.log_notification(message)

    def on_roi_changed(self, roi):
        self.current_roi = roi
        self.use_roi = roi is not None
        if self.use_roi:
            self.log_notification(f"Danger zone defined: {roi}")
        else:
            self.log_notification("Danger zone cleared")

    def clear_roi(self):
        self.video_label.clear_roi()
        self.current_roi = None
        self.use_roi = False
        self.log_notification("Danger zone removed")

    def on_frame(self, frame: np.ndarray):
        self.frame_count += 1
        self.last_frame = frame.copy()
        now = time.time()
        if self.last_fps_timestamp is not None and now > self.last_fps_timestamp:
            self.fps = 0.9 * self.fps + 0.1 * (1.0 / max(now - self.last_fps_timestamp, 1e-6))
        self.last_fps_timestamp = now

        if self.night_mode_enabled and self.is_dark_frame(frame):
            frame = self.apply_night_enhancement(frame)

        motion_detected, motion_mask, motion_pct = self.motion_detector.detect_motion(frame)
        run_detection = True
        if self.enable_motion_gating and not motion_detected:
            run_detection = self.frame_count % self.detection_frame_interval == 0

        detections = []
        if self.detector and run_detection:
            detections = self.detector.detect(frame)
        person_count = len(detections)

        face_results = []
        if self.face_engine is not None and (detections or self.frame_count % self.detection_frame_interval == 0):
            face_results = self.face_engine.recognize(frame)

        if detections or face_results:
            self.last_person_seen_time = now

        tracked_entries, tracked_exits = self.person_tracker.update_tracks(face_results, now)
        for track in tracked_entries:
            if track.known:
                self.log_notification(f"{track.name} entered")
                self.db.log_entry(track.name, track.known, datetime.fromtimestamp(track.first_seen), notes="Entry detected")
            else:
                self.log_notification(f"Unknown person detected: {track.name}")
                self.db.log_entry(track.name, track.known, datetime.fromtimestamp(track.first_seen), notes="Unknown entry")

        for track in tracked_exits:
            duration_seconds = track.duration
            self.db.update_entry(track.name, datetime.fromtimestamp(track.last_seen), duration_seconds)
            self.log_notification(f"{track.name} left after {timedelta(seconds=int(duration_seconds))}")

        person_present = False
        if self.last_person_seen_time is not None:
            person_present = now - self.last_person_seen_time < 2.5

        if person_present and not self.last_person_present:
            self.capture_manager.save_frame(frame, prefix="person_entry")
            self.log_notification("Person entered view and image saved.")
        self.last_person_present = person_present

        if self.use_roi and self.current_roi is not None:
            roi_frame = self.video_label.get_roi(frame.shape[1], frame.shape[0])
            if roi_frame is not None:
                self.current_roi = roi_frame
                self.draw_roi(frame, self.current_roi)

        self.draw_detections(frame, detections)
        self.draw_face_recognition(frame, face_results)
        self.draw_motion_overlay(frame, motion_mask, motion_detected)

        unknown_faces = [face for face in face_results if not face.get("known", False)]
        if unknown_faces:
            self.draw_alert_overlay(frame)
            self.handle_person_alert(frame, unknown_faces)

        known_count, unknown_count = self.person_tracker.active_counts()
        self.known_person_count = known_count
        self.unknown_person_count = unknown_count

        self.stats_persons.setText(f"Persons detected: {person_count}")
        self.stats_known_persons.setText(f"Known persons: {known_count}")
        self.stats_unknown_persons.setText(f"Unknown persons: {unknown_count}")
        self.stats_motion.setText(f"Motion: {'Yes' if motion_detected else 'No'} ({motion_pct:.1f}%)")
        self.stats_fps.setText(f"FPS: {self.fps:.1f}")

        if self.recording_enabled:
            self.recording_manager.push_frame(frame)

        self.display_frame(frame)

    def is_dark_frame(self, frame: np.ndarray) -> bool:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return np.mean(gray) < 50

    def apply_night_enhancement(self, frame: np.ndarray) -> np.ndarray:
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        l = cv2.equalizeHist(l)
        lab = cv2.merge((l, a, b))
        return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    def is_alert_condition(self, detections: list, motion_detected: bool) -> bool:
        if detections:
            if self.use_roi and self.current_roi is not None:
                return any(self.rectangles_intersect(self.current_roi, d["bbox"]) for d in detections)
            return True

        if motion_detected and self.use_roi and self.current_roi is not None:
            return True

        return False

    def rectangles_intersect(self, roi: tuple, bbox: tuple, threshold: float = 0.12) -> bool:
        x1, y1, w, h = roi
        bx1, by1, bx2, by2 = bbox
        x2, y2 = x1 + w, y1 + h
        inter_left = max(x1, bx1)
        inter_top = max(y1, by1)
        inter_right = min(x2, bx2)
        inter_bottom = min(y2, by2)
        if inter_right <= inter_left or inter_bottom <= inter_top:
            return False
        inter_area = (inter_right - inter_left) * (inter_bottom - inter_top)
        bbox_area = (bx2 - bx1) * (by2 - by1)
        return inter_area / float(bbox_area + 1e-6) >= threshold

    def draw_detections(self, frame: np.ndarray, detections: list):
        for detection in detections:
            x1, y1, x2, y2 = detection["bbox"]
            conf = detection["confidence"]
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 180, 255), 2)
            label = f"Person {conf:.2f}"
            cv2.putText(frame, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 1)

    def draw_face_recognition(self, frame: np.ndarray, face_results: list):
        for face in face_results:
            x1, y1, x2, y2 = face["bbox"]
            name = face.get("name", "Unknown Person")
            known = face.get("known", False)
            color = (0, 220, 0) if known else (0, 80, 255)
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, name, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 1)

    def draw_roi(self, frame: np.ndarray, roi: tuple):
        x, y, w, h = roi
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, "Danger Zone", (x, max(20, y - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    def draw_motion_overlay(self, frame: np.ndarray, motion_mask: np.ndarray, motion_detected: bool):
        if motion_mask is None:
            return
        overlay = cv2.cvtColor(motion_mask, cv2.COLOR_GRAY2BGR)
        alpha = 0.18 if motion_detected else 0.08
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)
        if motion_detected:
            cv2.putText(frame, "Motion Detected", (14, frame.shape[0] - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 180, 255), 2)

    def draw_alert_overlay(self, frame: np.ndarray):
        height, width = frame.shape[:2]
        cv2.rectangle(frame, (0, 0), (width, 40), (0, 0, 255), -1)
        cv2.putText(frame, "DANGER: UNKNOWN PERSON(S) DETECTED", (12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    def handle_person_alert(self, frame: np.ndarray, unknown_faces: list):
        now = datetime.now()
        if now - self.last_alert_time < timedelta(seconds=ALERT_COOLDOWN_SECONDS):
            return
        self.last_alert_time = now
        self.person_alerts += 1
        self.stats_alerts.setText(f"Alerts: {self.person_alerts}")

        saved_path = None
        if self.auto_screenshot:
            saved_path = self.capture_manager.save_frame(frame, prefix="unknown_alert")

        self.db.log_event("UnknownAlert", f"Unknown person alert with {len(unknown_faces)} face(s)")
        self.log_notification(f"Unknown person detected and alarm triggered.")

        if self.alert_enabled:
            threading.Thread(target=self.play_alarm_sound, args=(4,), daemon=True).start()

    def play_alarm_sound(self, duration: int = 3):
        try:
            if platform.system() == "Windows":
                import winsound
                freq = 1000
                interval = 300
                for _ in range(int(duration * 1000 / interval)):
                    winsound.Beep(freq, interval)
            else:
                import pygame
                pygame.mixer.init()
                sample_rate = 22050
                length = 0.25
                t = np.linspace(0, length, int(sample_rate * length), False)
                tone = np.sin(2 * np.pi * 880 * t)
                audio = np.int16(tone * 32767)
                sound = pygame.sndarray.make_sound(audio)
                sound.play(-1)
                time.sleep(duration)
                sound.stop()
                pygame.mixer.quit()
        except Exception as exc:
            logger.warning(f"Alarm sound error: {exc}")


    def display_frame(self, frame: np.ndarray):
        frame = self.apply_zoom(frame)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = QImage(rgb.data, rgb.shape[1], rgb.shape[0], QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(image)
        target = self.video_label.size()
        scaled = pixmap.scaled(target, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.video_label.setPixmap(scaled)

    def apply_zoom(self, frame: np.ndarray) -> np.ndarray:
        if self.zoom_level <= 1.0:
            return frame
        h, w = frame.shape[:2]
        crop_w = int(w / self.zoom_level)
        crop_h = int(h / self.zoom_level)
        x = max(0, (w - crop_w) // 2)
        y = max(0, (h - crop_h) // 2)
        cropped = frame[y : y + crop_h, x : x + crop_w]
        return cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)

    def capture_manual_screenshot(self):
        if self.last_frame is None:
            QMessageBox.warning(self, "Capture Warning", "No live frame available yet.")
            return
        path = self.capture_manager.save_frame(self.last_frame, prefix="manual")
        self.log_notification(f"Manual screenshot saved: {path.name}")

    def open_capture_folder(self):
        path = str(CAPTURE_DIR.resolve())
        if os.path.isdir(path):
            os.startfile(path)
        else:
            QMessageBox.warning(self, "Folder Missing", "Capture folder does not exist yet.")

    def open_recordings_folder(self):
        path = str(RECORDINGS_DIR.resolve())
        if os.path.isdir(path):
            os.startfile(path)
        else:
            QMessageBox.warning(self, "Folder Missing", "Recordings folder does not exist yet.")

    def export_logs(self):
        target_file, _ = QFileDialog.getSaveFileName(self, "Export Attendance Logs", str(Path.cwd() / "attendance_logs.csv"), "CSV Files (*.csv)")
        if not target_file:
            return
        try:
            self.db.export_entries_csv(Path(target_file))
            QMessageBox.information(self, "Export Complete", "Attendance logs exported successfully.")
            self.log_notification(f"Attendance logs exported to {target_file}")
        except Exception as exc:
            QMessageBox.warning(self, "Export Failed", f"Could not export logs: {exc}")
            logger.error(f"Export logs error: {exc}")

    def cleanup_old_recordings(self):
        try:
            cutoff = datetime.now() - timedelta(days=MAX_STORAGE_DAYS)
            for root, _, files in os.walk(RECORDINGS_DIR):
                for filename in files:
                    path = Path(root) / filename
                    if path.suffix.lower() in {".mp4", ".avi"}:
                        mtime = datetime.fromtimestamp(path.stat().st_mtime)
                        if mtime < cutoff:
                            path.unlink()
                            logger.info(f"Removed old recording: {path}")
        except Exception as exc:
            logger.warning(f"Cleanup old recordings failed: {exc}")

    def update_stats(self):
        if self.monitor_start:
            elapsed = datetime.now() - self.monitor_start
            self.stats_uptime.setText(f"Uptime: {str(elapsed).split('.')[0]}")
        self.stats_detector_type.setText(f"Detector: {self.detector_type}")

    def closeEvent(self, event):
        self.stop_monitoring()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())




