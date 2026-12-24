from app.models.base import BaseEntity


class Place(BaseEntity):
    def __init__(self, title, description, price, latitude, longitude, owner):
        super().__init__()
        self.title = self._validate_title(title)
        self.description = description or ""
        self.price = self._validate_price(price)
        self.latitude = self._validate_latitude(latitude)
        self.longitude = self._validate_longitude(longitude)
        self.owner = owner
        self.owner_id = getattr(owner, "id", owner)
        self.reviews = []
        self.amenities = []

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
        if review not in self.reviews:
            self.reviews.append(review)

    def remove_review(self, review):
        if review in self.reviews:
            self.reviews.remove(review)

    def add_amenity(self, amenity):
        if amenity not in self.amenities:
            self.amenities.append(amenity)

    def remove_amenity(self, amenity_id):
        self.amenities = [a for a in self.amenities if getattr(a, "id", a) != amenity_id]
