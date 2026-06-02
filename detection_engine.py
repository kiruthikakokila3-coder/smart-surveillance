"""
Detection engine for motion and face detection
"""

import cv2
import numpy as np
from collections import deque
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class MotionDetector:
    """Detects motion in video frames"""
    
    def __init__(self, threshold=500, history_size=2):
        self.threshold = threshold
        self.background_subtractor = cv2.createBackgroundSubtractorMOG2()
        self.prev_frame = None
        self.motion_history = deque(maxlen=history_size)
        
    def detect_motion(self, frame):
        """
        Detect motion in the current frame
        Returns: motion_detected (bool), motion_mask, motion_percentage
        """
        # Apply background subtraction
        fg_mask = self.background_subtractor.apply(frame)
        
        # Apply morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        
        # Calculate motion percentage
        motion_pixels = cv2.countNonZero(fg_mask)
        total_pixels = fg_mask.shape[0] * fg_mask.shape[1]
        motion_percentage = (motion_pixels / total_pixels) * 100
        
        # Store in history
        motion_detected = motion_pixels > self.threshold
        self.motion_history.append(motion_detected)
        
        # Motion is detected if present in recent history
        consistent_motion = sum(self.motion_history) > len(self.motion_history) / 2
        
        return consistent_motion, fg_mask, motion_percentage
    
    def set_threshold(self, threshold):
        """Adjust motion detection threshold"""
        self.threshold = threshold


class FaceDetector:
    """Detects faces in video frames"""
    
    def __init__(self):
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
    def detect_faces(self, frame, scale_factor=1.1, min_neighbors=5):
        """
        Detect faces in the current frame
        Returns: faces (list of rectangles), gray_frame
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=scale_factor,
            minNeighbors=min_neighbors,
            minSize=(30, 30)
        )
        
        return faces, gray
    
    def detect_eyes(self, frame, face_roi):
        """Detect eyes within a face region"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        eyes = self.eye_cascade.detectMultiScale(gray[face_roi[1]:face_roi[1]+face_roi[3], 
                                                      face_roi[0]:face_roi[0]+face_roi[2]],
                                                scaleFactor=1.1,
                                                minNeighbors=10)
        return eyes


class NightModeProcessor:
    """Enhances images for night mode"""
    
    @staticmethod
    def apply_night_mode(frame, brightness=1.5, contrast=2.0):
        """
        Apply night mode enhancement to frame
        """
        # Convert to LAB color space
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Enhance brightness
        l = cv2.convertScaleAbs(l, alpha=brightness, beta=0)
        
        # Enhance contrast
        l = cv2.convertScaleAbs(l, alpha=contrast, beta=0)
        
        # Merge channels
        lab = cv2.merge([l, a, b])
        frame = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        enhanced = clahe.apply(gray)
        frame = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)
        
        return frame
    
    @staticmethod
    def is_dark_frame(frame, threshold=50):
        """Check if frame is too dark (night mode needed)"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        return brightness < threshold


class FrameAnalyzer:
    """Analyzes frames for threats"""
    
    def __init__(self):
        self.motion_detector = MotionDetector()
        self.face_detector = FaceDetector()
        self.night_processor = NightModeProcessor()
        self.threat_level = 0  # 0: safe, 1: motion, 2: face detected
        
    def analyze_frame(self, frame, enable_motion=True, enable_face=True, 
                     enable_night_mode=True):
        """
        Comprehensive frame analysis
        Returns: analysis_result (dict)
        """
        result = {
            'motion_detected': False,
            'faces': [],
            'threat_level': 0,
            'night_mode': False,
            'processed_frame': frame.copy(),
            'motion_mask': None,
            'motion_percentage': 0
        }
        
        # Night mode check
        if enable_night_mode and self.night_processor.is_dark_frame(frame):
            result['night_mode'] = True
            frame = self.night_processor.apply_night_mode(frame)
            result['processed_frame'] = frame
        
        # Motion detection
        if enable_motion:
            motion_detected, motion_mask, motion_pct = self.motion_detector.detect_motion(frame)
            result['motion_detected'] = motion_detected
            result['motion_mask'] = motion_mask
            result['motion_percentage'] = motion_pct
            if motion_detected:
                result['threat_level'] = 1
        
        # Face detection
        if enable_face:
            faces, gray = self.face_detector.detect_faces(frame)
            result['faces'] = faces
            if len(faces) > 0:
                result['threat_level'] = 2
        
        return result


class ThreatAnalyzer:
    """Analyzes threat patterns"""
    
    def __init__(self, max_history=100):
        self.threat_history = deque(maxlen=max_history)
        self.face_count_history = deque(maxlen=max_history)
        
    def update(self, threat_level, face_count):
        """Update threat history"""
        self.threat_history.append(threat_level)
        self.face_count_history.append(face_count)
    
    def get_threat_trend(self, window=10):
        """Get recent threat trend"""
        if len(self.threat_history) < window:
            return np.mean(self.threat_history) if self.threat_history else 0
        return np.mean(list(self.threat_history)[-window:])
    
    def get_anomaly_score(self):
        """Calculate anomaly score based on history"""
        if len(self.threat_history) < 5:
            return 0
        
        recent = list(self.threat_history)[-5:]
        return max(recent)
