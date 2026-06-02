import os
import shutil
import cv2
import psutil
from pathlib import Path
from datetime import datetime


class StorageManager:
    """Manage local storage folders, file saving, and storage warnings."""

    def __init__(self, base_dir: Path = None):
        self.base_dir = Path(base_dir or Path(__file__).resolve().parent)
        self.photos_dir = self.base_dir / "Photos"
        self.videos_dir = self.base_dir / "Videos"
        self.alerts_dir = self.base_dir / "Alerts"
        self.logs_dir = self.base_dir / "Logs"
        self.backups_dir = self.base_dir / "Backups"
        self.ensure_directories()

    def ensure_directories(self):
        for folder in [self.photos_dir, self.videos_dir, self.alerts_dir, self.logs_dir, self.backups_dir]:
            folder.mkdir(parents=True, exist_ok=True)

    def format_timestamp(self, prefix: str = None):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}_{ts}" if prefix else ts

    def get_storage_info(self):
        usage = psutil.disk_usage(self.base_dir)
        return {
            "total": usage.total,
            "used": usage.used,
            "free": usage.free,
            "percent": usage.percent,
        }

    def is_storage_low(self, percent_threshold: float = 90.0):
        return self.get_storage_info()["percent"] >= percent_threshold

    def archive_old_files(self, keep_last: int = 50):
        for folder in [self.photos_dir, self.videos_dir, self.alerts_dir]:
            files = sorted(folder.glob("*.*"), key=lambda p: p.stat().st_mtime, reverse=True)
            older = files[keep_last:]
            for file in older:
                archive_folder = self.backups_dir / folder.name
                archive_folder.mkdir(parents=True, exist_ok=True)
                shutil.move(str(file), archive_folder / file.name)

    def save_photo(self, frame, prefix: str = "photo") -> Path:
        filename = self.format_timestamp(prefix) + ".jpg"
        path = self.photos_dir / filename
        cv2.imwrite(str(path), frame)
        return path

    def save_alert_photo(self, frame, prefix: str = "alert") -> Path:
        filename = self.format_timestamp(prefix) + ".jpg"
        path = self.alerts_dir / filename
        cv2.imwrite(str(path), frame)
        return path

    def save_video_path(self, prefix: str = "recording", extension: str = "avi") -> Path:
        filename = self.format_timestamp(prefix) + f".{extension}"
        return self.videos_dir / filename

    def open_folder(self, path: Path):
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            os.startfile(str(path))
        elif os.name == "posix":
            os.system(f"xdg-open '{path}'")
        else:
            raise RuntimeError("Open folder is not supported on this platform.")
