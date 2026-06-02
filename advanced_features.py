"""
Advanced features for Smart Intruder Alert System
Includes face recognition, advanced filtering, and integrations
"""

import numpy as np
import cv2
import logging
from pathlib import Path
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class FaceRecognitionManager:
    """
    Face recognition for known/unknown person detection
    Requires: pip install face_recognition
    """
    
    def __init__(self, known_faces_dir=None):
        try:
            import face_recognition
            self.face_recognition = face_recognition
            self.enabled = True
        except ImportError:
            logger.warning("face_recognition library not installed. Install with: pip install face_recognition")
            self.enabled = False
            return
        
        self.known_faces_dir = Path(known_faces_dir) if known_faces_dir else Path("known_faces")
        self.known_faces = []
        self.known_names = []
        self.load_known_faces()
    
    def load_known_faces(self):
        """Load known faces from directory"""
        if not self.enabled:
            return
        
        try:
            for person_dir in self.known_faces_dir.iterdir():
                if person_dir.is_dir():
                    person_name = person_dir.name
                    for image_path in person_dir.glob("*.jpg"):
                        image = cv2.imread(str(image_path))
                        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                        
                        face_encodings = self.face_recognition.face_encodings(rgb_image)
                        if face_encodings:
                            self.known_faces.append(face_encodings[0])
                            self.known_names.append(person_name)
                        
                        logger.info(f"Loaded face for: {person_name}")
        
        except Exception as e:
            logger.error(f"Error loading known faces: {e}")
    
    def identify_faces(self, frame):
        """
        Identify faces in frame as known or unknown
        
        Returns: list of (face_location, name, confidence)
        """
        if not self.enabled:
            return []
        
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            face_locations = self.face_recognition.face_locations(rgb_frame)
            face_encodings = self.face_recognition.face_encodings(rgb_frame, face_locations)
            
            results = []
            
            for face_encoding, face_location in zip(face_encodings, face_locations):
                # Compare with known faces
                matches = self.face_recognition.compare_faces(
                    self.known_faces,
                    face_encoding,
                    tolerance=0.6
                )
                name = "UNKNOWN"
                confidence = 0.0
                
                face_distances = self.face_recognition.face_distance(
                    self.known_faces,
                    face_encoding
                )
                
                if len(face_distances) > 0:
                    best_match_index = np.argmin(face_distances)
                    if matches[best_match_index]:
                        name = self.known_names[best_match_index]
                        confidence = 1 - face_distances[best_match_index]
                
                results.append((face_location, name, confidence))
            
            return results
        
        except Exception as e:
            logger.error(f"Error identifying faces: {e}")
            return []


class AdvancedMotionAnalyzer:
    """Advanced motion analysis with zone-based detection"""
    
    def __init__(self, frame_shape):
        self.frame_shape = frame_shape
        self.background_subtractor = cv2.createBackgroundSubtractorKNN()
        self.motion_zones = []
        self.motion_history = {}
    
    def define_zone(self, zone_id, polygon_points):
        """Define a detection zone with polygon"""
        self.motion_zones.append({
            'id': zone_id,
            'polygon': np.array(polygon_points),
            'motion_count': 0,
            'last_detection': None
        })
    
    def analyze_motion_by_zone(self, frame):
        """Analyze motion in defined zones"""
        fg_mask = self.background_subtractor.apply(frame)
        
        zone_results = {}
        
        for zone in self.motion_zones:
            zone_mask = cv2.drawContours(
                np.zeros_like(fg_mask),
                [zone['polygon']],
                0,
                255,
                -1
            )
            
            zone_motion = cv2.bitwise_and(fg_mask, zone_mask)
            motion_pixels = cv2.countNonZero(zone_motion)
            
            zone['motion_count'] = motion_pixels
            zone['last_detection'] = datetime.now()
            
            zone_results[zone['id']] = {
                'motion_pixels': motion_pixels,
                'motion_percentage': (motion_pixels / zone_mask.size) * 100
            }
        
        return zone_results


class VehicleDetectionModule:
    """Optional: Detect vehicles (requires YOLOv3 or similar)"""
    
    def __init__(self):
        try:
            # You would need to download YOLOv3 weights and config
            self.enabled = False
            logger.info("Vehicle detection disabled (requires YOLOv3 setup)")
        except Exception as e:
            logger.error(f"Could not initialize vehicle detection: {e}")
            self.enabled = False
    
    def detect_vehicles(self, frame):
        """Detect vehicles in frame"""
        if not self.enabled:
            return []
        return []


class IntrusionPattern:
    """Detect intrusion patterns and suspicious behavior"""
    
    def __init__(self, max_history=300):  # 10 seconds at 30fps
        self.motion_history = np.zeros(max_history)
        self.max_history = max_history
        self.index = 0
        self.alerts = []
    
    def update(self, motion_detected):
        """Update motion pattern"""
        self.motion_history[self.index] = 1 if motion_detected else 0
        self.index = (self.index + 1) % self.max_history
    
    def detect_suspicious_pattern(self):
        """
        Detect suspicious patterns:
        - Rapid motion changes
        - Consistent motion in unusual times
        - Repeated access patterns
        """
        # Check for sustained motion
        recent_motion = self.motion_history[-30:]  # Last 1 second
        sustained_motion_ratio = np.sum(recent_motion) / len(recent_motion)
        
        if sustained_motion_ratio > 0.8:
            return "SUSTAINED_MOTION", 0.8
        
        # Check for rapid changes
        motion_changes = np.diff(self.motion_history)
        rapid_changes = np.sum(np.abs(motion_changes[-30:]))
        
        if rapid_changes > 10:
            return "RAPID_CHANGES", min(1.0, rapid_changes / 20)
        
        return None, 0.0


class DatabaseLogger:
    """Log events to SQLite database"""
    
    def __init__(self, db_path="events.db"):
        try:
            import sqlite3
            self.sqlite3 = sqlite3
            self.db_path = db_path
            self.init_database()
        except ImportError:
            logger.warning("sqlite3 not available")
    
    def init_database(self):
        """Initialize SQLite database"""
        try:
            conn = self.sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    event_type TEXT,
                    severity TEXT,
                    details TEXT,
                    image_path TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def log_event(self, event_type, severity, details, image_path=None):
        """Log event to database"""
        try:
            conn = self.sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO events (event_type, severity, details, image_path)
                VALUES (?, ?, ?, ?)
            ''', (event_type, severity, details, image_path))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error logging event to database: {e}")
    
    def get_events(self, event_type=None, days=1):
        """Retrieve events from database"""
        try:
            conn = self.sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            since = datetime.now() - timedelta(days=days)
            
            if event_type:
                cursor.execute('''
                    SELECT * FROM events
                    WHERE event_type = ? AND timestamp > ?
                    ORDER BY timestamp DESC
                ''', (event_type, since))
            else:
                cursor.execute('''
                    SELECT * FROM events
                    WHERE timestamp > ?
                    ORDER BY timestamp DESC
                ''', (since,))
            
            results = cursor.fetchall()
            conn.close()
            
            return results
        except Exception as e:
            logger.error(f"Error retrieving events: {e}")
            return []


class PerformanceMonitor:
    """Monitor system performance"""
    
    def __init__(self):
        self.frame_times = []
        self.processing_times = []
        self.max_history = 100
    
    def record_frame_time(self, frame_time):
        """Record frame processing time"""
        self.frame_times.append(frame_time)
        if len(self.frame_times) > self.max_history:
            self.frame_times.pop(0)
    
    def record_processing_time(self, proc_time):
        """Record detection processing time"""
        self.processing_times.append(proc_time)
        if len(self.processing_times) > self.max_history:
            self.processing_times.pop(0)
    
    def get_fps(self):
        """Get average FPS"""
        if len(self.frame_times) == 0:
            return 0
        avg_frame_time = np.mean(self.frame_times)
        return 1.0 / avg_frame_time if avg_frame_time > 0 else 0
    
    def get_processing_time_ms(self):
        """Get average processing time in ms"""
        if len(self.processing_times) == 0:
            return 0
        return np.mean(self.processing_times) * 1000
    
    def get_stats(self):
        """Get performance statistics"""
        return {
            'fps': self.get_fps(),
            'processing_time_ms': self.get_processing_time_ms(),
            'frame_count': len(self.frame_times),
            'avg_frame_time_ms': np.mean(self.frame_times) * 1000 if self.frame_times else 0
        }
