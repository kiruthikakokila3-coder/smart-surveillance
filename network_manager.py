import socket
import requests
import threading
from datetime import datetime


class NetworkManager:
    """Track connectivity state and schedule sync operations."""

    def __init__(self, test_host: str = "https://www.google.com", timeout: float = 3.0):
        self.test_host = test_host
        self.timeout = timeout
        self.online = False
        self.last_checked = None
        self.network_type = "Unknown"
        self.lock = threading.Lock()

    def check_connectivity(self) -> bool:
        try:
            response = requests.get(self.test_host, timeout=self.timeout)
            is_online = response.status_code == 200
        except Exception:
            is_online = False
        self.online = is_online
        self.last_checked = datetime.now()
        self.network_type = self.resolve_network_type() if is_online else "Offline"
        return self.online

    def resolve_network_type(self) -> str:
        try:
            if socket.gethostname():
                # Basic heuristic: if wlan0 exists on Linux or Wi-Fi active on Windows
                return "Wi-Fi / Mobile"
        except Exception:
            pass
        return "Online"

    def get_status(self):
        return {
            "online": self.online,
            "network_type": self.network_type,
            "last_checked": self.last_checked,
        }

    def sync_pending_data(self, pending_files):
        if not self.online or not pending_files:
            return False
        # Placeholder for upload or sync operations.
        return True
