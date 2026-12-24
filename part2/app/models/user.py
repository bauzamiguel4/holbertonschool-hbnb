import re
from app.models.base import BaseEntity


class User(BaseEntity):
    def __init__(self, first_name, last_name, email, password_hash="", is_admin=False):
        super().__init__()
        self.first_name = self._validate_name(first_name, "first_name")
        self.last_name = self._validate_name(last_name, "last_name")
        self.email = self._validate_email(email)
        self.password_hash = password_hash
        self.is_admin = bool(is_admin)

    @staticmethod
    def _validate_name(value, field_name):
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > 50:
            raise ValueError(f"{field_name} must be a non-empty string up to 50 characters")
        return value.strip()

    @staticmethod
    def _validate_email(value):
        if not isinstance(value, str) or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value.strip()):
            raise ValueError("Invalid email address")
        return value.strip().lower()

    def update_profile(self, data):
        if "first_name" in data:
            data = dict(data)
            data["first_name"] = self._validate_name(data["first_name"], "first_name")
        if "last_name" in data:
            data = dict(data)
            data["last_name"] = self._validate_name(data["last_name"], "last_name")
        if "email" in data:
            data = dict(data)
            data["email"] = self._validate_email(data["email"])
        self.update(data)