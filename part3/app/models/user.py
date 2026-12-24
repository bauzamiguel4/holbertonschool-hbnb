import re
from app.extensions import bcrypt, db
from app.models.base import BaseEntity


class User(BaseEntity):
    __tablename__ = "users"

    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True, index=True)
    password = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)

    places = db.relationship("Place", backref="owner", lazy=True, cascade="all, delete-orphan")
    reviews = db.relationship("Review", backref="author", lazy=True, cascade="all, delete-orphan")

    def __init__(self, first_name, last_name, email, password=None, is_admin=False, **kwargs):
        super().__init__(**kwargs)
        self.first_name = self._validate_name(first_name, "first_name")
        self.last_name = self._validate_name(last_name, "last_name")
        self.email = self._validate_email(email)
        self.password = None
        if password is not None:
            self.hash_password(password)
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

    def hash_password(self, password):
        if not isinstance(password, str) or not password:
            raise ValueError("Password must be a non-empty string")
        self.password = bcrypt.generate_password_hash(password).decode("utf-8")

    def verify_password(self, password):
        if not self.password or not isinstance(password, str):
            return False
        return bcrypt.check_password_hash(self.password, password)

    def update_profile(self, data):
        data = dict(data)
        if "first_name" in data:
            data["first_name"] = self._validate_name(data["first_name"], "first_name")
        if "last_name" in data:
            data["last_name"] = self._validate_name(data["last_name"], "last_name")
        if "email" in data:
            data["email"] = self._validate_email(data["email"])
        if "password" in data:
            self.hash_password(data.pop("password"))
        self.update(data)
