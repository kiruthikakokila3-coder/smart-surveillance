import threading
import logging
from typing import List, Tuple

logger = logging.getLogger(__name__)

try:
    import bluetooth
    BLUETOOTH_AVAILABLE = True
except Exception:
    bluetooth = None
    BLUETOOTH_AVAILABLE = False


class BluetoothManager:
    """Scan for Bluetooth devices and manage simple pairing interface."""

    def __init__(self):
        self.available = BLUETOOTH_AVAILABLE
        self.last_scan = []
        self.connected_device = None

    def scan_devices(self, duration: int = 8) -> List[Tuple[str, str]]:
        if not self.available:
            logger.warning("Bluetooth not available on this platform.")
            return []
        try:
            devices = bluetooth.discover_devices(duration=duration, lookup_names=True)
            self.last_scan = devices
            return devices
        except Exception as exc:
            logger.error(f"Bluetooth scan failed: {exc}")
            return []

    def pair_device(self, address: str) -> bool:
        if not self.available:
            return False
        try:
            # PyBluez does not support pairing directly on all platforms;
            # pairing is handled by OS Bluetooth settings.
            self.connected_device = address
            return True
        except Exception as exc:
            logger.error(f"Bluetooth pairing failed: {exc}")
            return False

    def get_status(self):
        return {
            "available": self.available,
            "connected_device": self.connected_device,
        }
