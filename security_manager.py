import json
import os
import hashlib
import secrets
from pathlib import Path


class SecurityManager:
    """Manage local credentials and secure PIN/password storage."""

    def __init__(self, settings_path: Path = None):
        self.settings_path = Path(settings_path or Path(__file__).resolve().parent / "user_settings.json")
        self.settings = {
            "username": "admin",
            "password_hash": None,
            "pin_hash": None,
            "salt": None,
            "authorized": False,
        }
        self.load_settings()

    def load_settings(self):
        if self.settings_path.exists():
            try:
                with open(self.settings_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                self.settings.update(loaded)
            except Exception:
                self.save_settings()
        else:
            self.set_default_password("admin123")
            self.set_pin("1234")
            self.save_settings()

    def save_settings(self):
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.settings_path, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=2)

    def _generate_salt(self) -> str:
        return secrets.token_hex(16)

    def _hash(self, secret: str, salt: str) -> str:
        secret_bytes = secret.encode("utf-8")
        salt_bytes = salt.encode("utf-8")
        return hashlib.pbkdf2_hmac("sha256", secret_bytes, salt_bytes, 200000).hex()

    def set_default_password(self, password: str):
        salt = self._generate_salt()
        self.settings["password_hash"] = self._hash(password, salt)
        self.settings["salt"] = salt
        self.settings["username"] = "admin"
        self.save_settings()

    def set_pin(self, pin: str):
        salt = self.settings.get("salt") or self._generate_salt()
        self.settings["pin_hash"] = self._hash(pin, salt)
        self.settings["salt"] = salt
        self.save_settings()

    def verify_password(self, password: str) -> bool:
        salt = self.settings.get("salt")
        if not salt or not self.settings.get("password_hash"):
            return False
        return self.settings["password_hash"] == self._hash(password, salt)

    def verify_pin(self, pin: str) -> bool:
        salt = self.settings.get("salt")
        if not salt or not self.settings.get("pin_hash"):
            return False
        return self.settings["pin_hash"] == self._hash(pin, salt)

    def login(self, username: str, password: str) -> bool:
        if username != self.settings.get("username"):
            return False
        authorized = self.verify_password(password)
        self.settings["authorized"] = authorized
        self.save_settings()
        return authorized

    def unlock_with_pin(self, pin: str) -> bool:
        authorized = self.verify_pin(pin)
        self.settings["authorized"] = authorized
        self.save_settings()
        return authorized

    def is_authorized(self) -> bool:
        return self.settings.get("authorized", False)
