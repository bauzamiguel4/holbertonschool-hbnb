from app.extensions import db
from app.models.base import BaseEntity


class Review(BaseEntity):
    __tablename__ = "reviews"

    text = db.Column(db.String(1024), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    place_id = db.Column(db.String(36), nullable=False, index=True)
    user_id = db.Column(db.String(36), nullable=False, index=True)

    def __init__(self, text, rating, place, user, **kwargs):
        super().__init__(**kwargs)
        self.text = self._validate_text(text)
        self.rating = self._validate_rating(rating)
        self.place_id = getattr(place, "id", place)
        self.user_id = getattr(user, "id", user)

    @staticmethod
    def _validate_text(value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("text must be a non-empty string")
        return value.strip()

    @staticmethod
    def _validate_rating(value):
        if isinstance(value, bool) or not isinstance(value, int) or not (1 <= value <= 5):
            raise ValueError("rating must be an integer between 1 and 5")
        return value
