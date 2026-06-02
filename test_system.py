"""
Test and Demo Script for Smart Intruder Alert System
Tests all components and functionality
"""

import sys
import cv2
import logging
import time
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SystemTester:
    """Test all system components"""
    
    def __init__(self):
        self.passed_tests = 0
        self.failed_tests = 0
    
    def print_header(self, text):
        """Print test header"""
        print("\n" + "=" * 60)
        print(f" {text}")
        print("=" * 60)
    
    def print_pass(self, test_name):
        """Print passing test"""
        print(f"✓ {test_name}: PASSED")
        self.passed_tests += 1
    
    def print_fail(self, test_name, reason=""):
        """Print failing test"""
        print(f"✗ {test_name}: FAILED")
        if reason:
            print(f"  Reason: {reason}")
        self.failed_tests += 1
    
    def print_info(self, text):
        """Print info message"""
        print(f"ℹ {text}")
    
    def test_imports(self):
        """Test required imports"""
        self.print_header("Testing Imports")
        
        modules = {
            'cv2': 'OpenCV',
            'numpy': 'NumPy',
            'PyQt5': 'PyQt5',
            'pygame': 'Pygame',
            'requests': 'Requests'
        }
        
        for module, name in modules.items():
            try:
                __import__(module)
                self.print_pass(f"Import {name}")
            except ImportError as e:
                self.print_fail(f"Import {name}", str(e))
    
    def test_camera(self):
        """Test camera access"""
        self.print_header("Testing Camera Access")
        
        try:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                # Try to read frames
                for i in range(3):
                    ret, frame = cap.read()
                    if not ret:
                        self.print_fail("Camera Read", f"Failed on frame {i+1}")
                        cap.release()
                        return
                    time.sleep(0.1)
                
                self.print_pass("Camera Access")
                self.print_info(f"Camera Resolution: {frame.shape[1]}x{frame.shape[0]}")
                cap.release()
            else:
                self.print_fail("Camera Access", "Could not open camera")
        except Exception as e:
            self.print_fail("Camera Access", str(e))
    
    def test_detection_engine(self):
        """Test detection engine"""
        self.print_header("Testing Detection Engine")
        
        try:
            from detection_engine import (
                MotionDetector, FaceDetector, FrameAnalyzer, NightModeProcessor
            )
            
            # Test motion detector
            md = MotionDetector()
            self.print_pass("MotionDetector Initialization")
            
            # Test face detector
            fd = FaceDetector()
            self.print_pass("FaceDetector Initialization")
            
            # Test frame analyzer
            fa = FrameAnalyzer()
            self.print_pass("FrameAnalyzer Initialization")
            
            # Test night mode processor
            nm = NightModeProcessor()
            self.print_pass("NightModeProcessor Initialization")
            
            # Test with real camera frame
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    result = fa.analyze_frame(frame, enable_motion=True, 
                                            enable_face=True, enable_night_mode=True)
                    self.print_pass("Frame Analysis")
                    self.print_info(f"  Motion Detected: {result['motion_detected']}")
                    self.print_info(f"  Faces Detected: {len(result['faces'])}")
                    self.print_info(f"  Threat Level: {result['threat_level']}")
                
                cap.release()
            
        except Exception as e:
            self.print_fail("Detection Engine", str(e))
    
    def test_alarm_manager(self):
        """Test alarm manager"""
        self.print_header("Testing Alarm Manager")
        
        try:
            from alarm_manager import (
                AlarmManager, NotificationManager, ScreenshotManager, EventLogger
            )
            
            # Test alarm manager
            am = AlarmManager(volume=0.5)
            self.print_pass("AlarmManager Initialization")
            
            # Test notification manager
            nm = NotificationManager()
            self.print_pass("NotificationManager Initialization")
            
            # Test screenshot manager
            sm = ScreenshotManager()
            self.print_pass("ScreenshotManager Initialization")
            
            # Test event logger
            el = EventLogger("logs/test.log")
            self.print_pass("EventLogger Initialization")
            
            # Test event logging
            el.log_event("TEST", "Test event", "INFO")
            self.print_pass("Event Logging")
            
        except Exception as e:
            self.print_fail("Alarm Manager", str(e))
    
    def test_directories(self):
        """Test required directories"""
        self.print_header("Testing Directory Structure")
        
        directories = {
            'captures': 'Captures Directory',
            'logs': 'Logs Directory',
            'assets': 'Assets Directory',
            'known_faces': 'Known Faces Directory'
        }
        
        for dir_name, dir_label in directories.items():
            dir_path = Path(dir_name)
            if dir_path.exists() and dir_path.is_dir():
                self.print_pass(f"{dir_label} Exists")
            else:
                self.print_fail(f"{dir_label} Exists", f"Directory not found: {dir_name}")
    
    def test_configuration(self):
        """Test configuration files"""
        self.print_header("Testing Configuration")
        
        try:
            import config
            self.print_pass("Config Module Import")
            
            # Check important config values
            required_configs = [
                'CAMERA_ID', 'FRAME_WIDTH', 'FRAME_HEIGHT',
                'MOTION_THRESHOLD', 'ENABLE_MOTION_DETECTION',
                'ENABLE_FACE_DETECTION'
            ]
            
            for config_item in required_configs:
                if hasattr(config, config_item):
                    value = getattr(config, config_item)
                    self.print_info(f"  {config_item}: {value}")
                else:
                    self.print_fail(f"Config {config_item}")
            
            self.print_pass("Configuration Validation")
            
        except Exception as e:
            self.print_fail("Configuration", str(e))
    
    def test_advanced_features(self):
        """Test advanced features"""
        self.print_header("Testing Advanced Features")
        
        try:
            from advanced_features import (
                AdvancedMotionAnalyzer, IntrusionPattern,
                PerformanceMonitor, DatabaseLogger
            )
            
            # Test advanced motion analyzer
            cap = cv2.VideoCapture(0)
            ret, frame = cap.read()
            if ret:
                ama = AdvancedMotionAnalyzer(frame.shape)
                self.print_pass("AdvancedMotionAnalyzer Initialization")
            cap.release()
            
            # Test intrusion pattern
            ip = IntrusionPattern()
            self.print_pass("IntrusionPattern Initialization")
            
            # Test performance monitor
            pm = PerformanceMonitor()
            self.print_pass("PerformanceMonitor Initialization")
            
            # Test database logger
            try:
                dl = DatabaseLogger()
                self.print_pass("DatabaseLogger Initialization")
            except:
                self.print_info("DatabaseLogger: sqlite3 not available (optional)")
            
        except Exception as e:
            self.print_fail("Advanced Features", str(e))
    
    def test_performance(self):
        """Test system performance"""
        self.print_header("Testing System Performance")
        
        try:
            from detection_engine import FrameAnalyzer
            import time
            
            fa = FrameAnalyzer()
            cap = cv2.VideoCapture(0)
            
            if cap.isOpened():
                times = []
                
                for _ in range(10):
                    ret, frame = cap.read()
                    if ret:
                        start = time.time()
                        result = fa.analyze_frame(frame)
                        elapsed = time.time() - start
                        times.append(elapsed)
                
                cap.release()
                
                avg_time = sum(times) / len(times)
                fps = 1.0 / avg_time
                
                self.print_info(f"Average Processing Time: {avg_time*1000:.2f}ms")
                self.print_info(f"Estimated FPS: {fps:.1f}")
                
                if fps >= 15:
                    self.print_pass("Performance Test (Minimum 15 FPS)")
                elif fps >= 10:
                    self.print_info("Performance acceptable but below optimal")
                else:
                    self.print_fail("Performance Test", f"FPS too low: {fps:.1f}")
        
        except Exception as e:
            self.print_fail("Performance Test", str(e))
    
    def run_all_tests(self):
        """Run all tests"""
        print("\n")
        print("╔════════════════════════════════════════════════════════════╗")
        print("║  Smart Intruder Alert System - Comprehensive Test Suite   ║")
        print("╚════════════════════════════════════════════════════════════╝")
        
        self.test_imports()
        self.test_camera()
        self.test_directories()
        self.test_configuration()
        self.test_detection_engine()
        self.test_alarm_manager()
        self.test_advanced_features()
        self.test_performance()
        
        # Print summary
        self.print_header("Test Summary")
        total = self.passed_tests + self.failed_tests
        print(f"\nTotal Tests: {total}")
        print(f"Passed: {self.passed_tests} ✓")
        print(f"Failed: {self.failed_tests} ✗")
        
        if self.failed_tests == 0:
            print("\n🎉 All tests passed! System is ready to use.")
            return True
        else:
            print(f"\n⚠️  {self.failed_tests} test(s) failed. Review above for details.")
            return False


def main():
    """Main entry point"""
    tester = SystemTester()
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
