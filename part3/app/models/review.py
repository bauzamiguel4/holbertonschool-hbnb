from app.models.base import BaseEntity


class Review(BaseEntity):
    def __init__(self, text, rating, place, user):
        super().__init__()
        self.text = self._validate_text(text)
        self.rating = self._validate_rating(rating)
        self.place = place
        self.place_id = getattr(place, "id", place)
        self.user = user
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
