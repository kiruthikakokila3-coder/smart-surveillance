"""
Alarm and notification manager
"""

import threading
import logging
from datetime import datetime
from pathlib import Path
import numpy as np

logger = logging.getLogger(__name__)

try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    pygame = None
    PYGAME_AVAILABLE = False
    logger.warning("pygame is not installed; alarm sounds will be disabled. Install with: pip install pygame")


class AlarmManager:
    """Manages alarm sounds and notifications"""
    
    def __init__(self, volume=0.8):
        self.pygame = pygame
        self.enabled = PYGAME_AVAILABLE
        self.volume = volume
        self.is_playing = False
        self.alarm_thread = None
        self.sound = None

        if self.enabled:
            try:
                self.pygame.mixer.init()
                self._generate_alarm_sound()
            except Exception as e:
                logger.warning(f"pygame mixer initialization failed: {e}. Alarm sounds disabled.")
                self.enabled = False
        
    def _generate_alarm_sound(self):
        """Generate a beep alarm sound if no sound file exists"""
        if not self.enabled:
            return

        try:
            # Create a simple alarm sound using numpy
            sample_rate = 44100
            duration = 0.5  # seconds
            frequency = 800  # Hz
            
            # Generate sine wave
            t = np.linspace(0, duration, int(sample_rate * duration))
            # Create a modulated sound (frequency sweep)
            waveform = (np.sin(2 * np.pi * frequency * t) * 32767).astype(np.int16)
            
            # Create pygame sound
            sound = self.pygame.sndarray.make_sound(np.array([waveform, waveform]))
            self.sound = sound
            
        except Exception as e:
            logger.error(f"Could not generate alarm sound: {e}")
    
    def play_alarm(self, duration=3, is_blocking=False):
        """
        Play alarm sound
        
        Args:
            duration: Duration to play alarm (seconds)
            is_blocking: If True, block until alarm finishes
        """
        if not self.enabled:
            logger.warning("AlarmManager is disabled because pygame is unavailable.")
            return

        if not is_blocking:
            thread = threading.Thread(
                target=self._play_alarm_thread,
                args=(duration,),
                daemon=True
            )
            thread.start()
            self.alarm_thread = thread
        else:
            self._play_alarm_thread(duration)
    
    def _play_alarm_thread(self, duration):
        """Internal method to play alarm in a thread"""
        if not self.enabled:
            return

        try:
            if self.is_playing:
                return
            
            self.is_playing = True
            
            if self.sound:
                self.pygame.mixer.music.load(self.sound)
                self.pygame.mixer.music.set_volume(self.volume)
            else:
                # Fallback: create alarm sound on the fly
                self._create_beep_sound()
            
            start_time = datetime.now()
            while (datetime.now() - start_time).total_seconds() < duration:
                if self.sound:
                    self.pygame.mixer.music.play()
                else:
                    self._create_beep_sound()
                    
                self.pygame.time.delay(500)  # Play beep every 500ms
                
        except Exception as e:
            logger.error(f"Error playing alarm: {e}")
        finally:
            self.is_playing = False
    
    def _create_beep_sound(self):
        """Create a simple beep sound using pygame"""
        if not self.enabled:
            return

        try:
            sample_rate = 44100
            duration = 0.2
            frequency = 1000
            
            t = np.linspace(0, duration, int(sample_rate * duration))
            waveform = (np.sin(2 * np.pi * frequency * t) * 32767 * self.volume).astype(np.int16)
            
            sound = self.pygame.sndarray.make_sound(np.array([waveform, waveform]))
            self.pygame.mixer.music.load(sound)
            self.pygame.mixer.music.play()
            
        except Exception as e:
            logger.error(f"Could not create beep sound: {e}")
    
    def stop_alarm(self):
        """Stop playing alarm"""
        if not self.enabled:
            self.is_playing = False
            return

        try:
            self.pygame.mixer.music.stop()
            self.is_playing = False
        except Exception as e:
            logger.error(f"Error stopping alarm: {e}")
    
    def set_volume(self, volume):
        """Set alarm volume (0.0 to 1.0)"""
        self.volume = max(0.0, min(1.0, volume))
        if self.enabled:
            try:
                self.pygame.mixer.music.set_volume(self.volume)
            except Exception as e:
                logger.error(f"Error setting volume: {e}")


class NotificationManager:
    """Manages various notifications"""
    
    def __init__(self):
        self.telegram_enabled = False
        self.email_enabled = False
        self.telegram_token = None
        self.telegram_chat_id = None
        
    def setup_telegram(self, token, chat_id):
        """Setup Telegram notifications"""
        self.telegram_token = token
        self.telegram_chat_id = chat_id
        self.telegram_enabled = bool(token and chat_id)
        logger.info("Telegram notifications enabled" if self.telegram_enabled else "Telegram disabled")
    
    def send_telegram_alert(self, message, image_path=None):
        """
        Send alert via Telegram
        
        Args:
            message: Alert message
            image_path: Optional path to image to send
        """
        if not self.telegram_enabled:
            return False
        
        try:
            import requests
            
            url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
            data = {
                'chat_id': self.telegram_chat_id,
                'text': message
            }
            
            response = requests.post(url, data=data)
            
            if image_path and response.ok:
                # Send image
                url_photo = f"https://api.telegram.org/bot{self.telegram_token}/sendPhoto"
                with open(image_path, 'rb') as photo:
                    requests.post(url_photo, files={'photo': photo}, data=data)
            
            return response.ok
            
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
            return False
    
    def send_email_alert(self, subject, body, recipients, image_path=None):
        """
        Send alert via Email
        
        Args:
            subject: Email subject
            body: Email body
            recipients: List of recipient emails
            image_path: Optional path to image attachment
        """
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.image import MIMEImage
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart()
            msg['Subject'] = subject
            msg['From'] = self.email_sender
            msg['To'] = ', '.join(recipients)
            
            msg.attach(MIMEText(body, 'plain'))
            
            if image_path:
                with open(image_path, 'rb') as img_file:
                    img = MIMEImage(img_file.read())
                    msg.attach(img)
            
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(self.email_sender, self.email_password)
                server.send_message(msg)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            return False


class ScreenshotManager:
    """Manages screenshot capture"""
    
    @staticmethod
    def capture_frame(frame, save_dir, prefix="intruder"):
        """
        Capture and save frame with timestamp
        
        Args:
            frame: OpenCV frame
            save_dir: Directory to save screenshot
            prefix: Filename prefix
            
        Returns:
            path to saved file
        """
        import cv2
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
            filename = f"{prefix}_{timestamp}.jpg"
            filepath = Path(save_dir) / filename
            
            # Ensure directory exists
            Path(save_dir).mkdir(parents=True, exist_ok=True)
            
            # Save frame
            success = cv2.imwrite(str(filepath), frame)
            
            if success:
                logger.info(f"Screenshot saved: {filepath}")
                return str(filepath)
            else:
                logger.error(f"Failed to save screenshot: {filepath}")
                return None
                
        except Exception as e:
            logger.error(f"Error capturing screenshot: {e}")
            return None


class EventLogger:
    """Logs all alert events"""
    
    def __init__(self, log_file):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def log_event(self, event_type, details, severity="INFO"):
        """
        Log an event
        
        Args:
            event_type: Type of event (MOTION, FACE, ALARM, etc.)
            details: Event details
            severity: Event severity (INFO, WARNING, CRITICAL)
        """
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
            log_entry = f"[{timestamp}] [{severity}] [{event_type}] {details}\n"
            
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
            
            logger.log(
                logging.INFO if severity == "INFO" else logging.WARNING if severity == "WARNING" else logging.CRITICAL,
                f"{event_type}: {details}"
            )
            
        except Exception as e:
            logger.error(f"Error logging event: {e}")
