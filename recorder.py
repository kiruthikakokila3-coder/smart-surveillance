import cv2
import time
from collections import deque
from pathlib import Path
from typing import Optional


class VideoRecorder:
    """Write a video file from frames."""

    def __init__(self, output_path: Path, frame_size: tuple, fps: float = 20.0, codec: str = "XVID"):
        self.output_path = output_path
        fourcc = cv2.VideoWriter_fourcc(*codec)
        self.writer = cv2.VideoWriter(str(output_path), fourcc, fps, frame_size)
        self.frame_size = frame_size
        self.fps = fps
        self.is_open = self.writer.isOpened()

    def write(self, frame):
        if self.is_open:
            if frame.shape[1::-1] != self.frame_size:
                frame = cv2.resize(frame, self.frame_size)
            self.writer.write(frame)

    def release(self):
        if self.is_open:
            self.writer.release()
            self.is_open = False


class VideoRecorderManager:
    """Manage continuous, manual, and triggered clip recordings."""

    def __init__(self, storage_manager, frame_size: tuple, fps: float = 20.0, buffer_seconds: int = 3):
        self.storage_manager = storage_manager
        self.frame_size = frame_size
        self.fps = fps
        self.continuous_writer: Optional[VideoRecorder] = None
        self.manual_writer: Optional[VideoRecorder] = None
        self.clip_writer: Optional[VideoRecorder] = None
        self.prebuffer = deque(maxlen=int(buffer_seconds * fps))
        self.clip_post_count = 0
        self.clip_frames_after_trigger = int(fps * 4)
        self.is_manual_recording = False

    def start_continuous_recording(self):
        if self.continuous_writer is None or not self.continuous_writer.is_open:
            path = self.storage_manager.save_video_path("continuous_recording")
            self.continuous_writer = VideoRecorder(path, self.frame_size, self.fps)
        return self.continuous_writer is_open

    def stop_continuous_recording(self):
        if self.continuous_writer:
            self.continuous_writer.release()
            self.continuous_writer = None

    def start_manual_recording(self):
        if self.manual_writer is None or not self.manual_writer.is_open:
            path = self.storage_manager.save_video_path("manual_recording")
            self.manual_writer = VideoRecorder(path, self.frame_size, self.fps)
            self.is_manual_recording = True
        return self.manual_writer.is_open

    def stop_manual_recording(self):
        if self.manual_writer:
            self.manual_writer.release()
            self.manual_writer = None
        self.is_manual_recording = False

    def trigger_clip(self, reason: str = "event"):
        if self.clip_writer and self.clip_writer.is_open:
            return None
        path = self.storage_manager.save_video_path(f"clip_{reason}")
        self.clip_writer = VideoRecorder(path, self.frame_size, self.fps)
        for frame in list(self.prebuffer):
            self.clip_writer.write(frame)
        self.clip_post_count = self.clip_frames_after_trigger
        return path

    def record_frame(self, frame):
        self.prebuffer.append(frame.copy())
        if self.continuous_writer and self.continuous_writer.is_open:
            self.continuous_writer.write(frame)
        if self.manual_writer and self.manual_writer.is_open:
            self.manual_writer.write(frame)
        if self.clip_writer and self.clip_writer.is_open:
            self.clip_writer.write(frame)
            self.clip_post_count -= 1
            if self.clip_post_count <= 0:
                self.clip_writer.release()
                self.clip_writer = None

    def stop_all(self):
        self.stop_continuous_recording()
        self.stop_manual_recording()
        if self.clip_writer:
            self.clip_writer.release()
            self.clip_writer = None
