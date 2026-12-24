from app.extensions import db
from app.models.base import BaseEntity


class Place(BaseEntity):
    __tablename__ = "places"

    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(1024), nullable=False, default="")
    price = db.Column(db.Float, nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    owner_id = db.Column(db.String(36), nullable=False, index=True)

    def __init__(self, title, description, price, latitude, longitude, owner, **kwargs):
        super().__init__(**kwargs)
        self.title = self._validate_title(title)
        self.description = description if description is not None else ""
        self.price = self._validate_price(price)
        self.latitude = self._validate_latitude(latitude)
        self.longitude = self._validate_longitude(longitude)
        self.owner_id = getattr(owner, "id", owner)
        self._owner_ref = owner if hasattr(owner, "id") else None
        self.reviews = []
        self.amenities = []

    @property
    def owner(self):
        return getattr(self, "_owner_ref", None)

    @owner.setter
    def owner(self, value):
        self.owner_id = getattr(value, "id", value)
        self._owner_ref = value if hasattr(value, "id") else None

    @staticmethod
    def _validate_title(value):
        if not isinstance(value, str) or not value.strip() or len(value.strip()) > 100:
            raise ValueError("title must be a non-empty string up to 100 characters")
        return value.strip()

    @staticmethod
    def _validate_price(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            raise ValueError("price must be a positive number")
        return float(value)

    @staticmethod
    def _validate_latitude(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not (-90.0 <= value <= 90.0):
            raise ValueError("latitude must be between -90 and 90")
        return float(value)

    @staticmethod
    def _validate_longitude(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not (-180.0 <= value <= 180.0):
            raise ValueError("longitude must be between -180 and 180")
        return float(value)

    def add_review(self, review):
        if not hasattr(self, "reviews") or self.reviews is None:
            self.reviews = []
        if review not in self.reviews:
            self.reviews.append(review)

    def remove_review(self, review):
        if hasattr(self, "reviews") and review in self.reviews:
            self.reviews.remove(review)

    def add_amenity(self, amenity):
        if not hasattr(self, "amenities") or self.amenities is None:
            self.amenities = []
        if amenity not in self.amenities:
            self.amenities.append(amenity)

    def remove_amenity(self, amenity_id):
        if not hasattr(self, "amenities") or self.amenities is None:
            self.amenities = []
            return
        self.amenities = [a for a in self.amenities if getattr(a, "id", a) != amenity_id]
