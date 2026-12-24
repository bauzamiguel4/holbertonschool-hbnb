from app.models.base import BaseEntity


class Amenity(BaseEntity):
    def __init__(self, name, description=""):
        super().__init__()
        self.name = self._validate_name(name)
        self.description = description or ""

    @staticmethod
    def _validate_name(value):
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > 50:
            raise ValueError("name must be a non-empty string up to 50 characters")
        return value.strip()
