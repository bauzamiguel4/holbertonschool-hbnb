from app.extensions import db
from app.models.base import BaseEntity


class Amenity(BaseEntity):
    __tablename__ = "amenities"

    name = db.Column(db.String(50), nullable=False, unique=True)
    description = db.Column(db.String(255), nullable=False, default="")

    def __init__(self, name, description="", **kwargs):
        super().__init__(**kwargs)
        self.name = self._validate_name(name)
        self.description = description if description is not None else ""

    @staticmethod
    def _validate_name(value):
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > 50:
            raise ValueError("name must be a non-empty string up to 50 characters")
        return value.strip()
