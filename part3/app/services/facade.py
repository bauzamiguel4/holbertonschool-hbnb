from app.models.amenity import Amenity
from app.models.place import Place
from app.models.review import Review
from app.models.user import User
from app.persistence.amenities import AmenityRepository
from app.persistence.places import PlaceRepository
from app.persistence.reviews import ReviewRepository
from app.persistence.users import UserRepository


class HBnBFacade:
    def __init__(self, user_repo=None, place_repo=None, review_repo=None, amenity_repo=None):
        self.user_repo = user_repo if user_repo is not None else UserRepository()
        self.place_repo = place_repo if place_repo is not None else PlaceRepository()
        self.review_repo = review_repo if review_repo is not None else ReviewRepository()
        self.amenity_repo = amenity_repo if amenity_repo is not None else AmenityRepository()

    def create_user(self, user_data):
        user = User(
            first_name=user_data["first_name"],
            last_name=user_data["last_name"],
            email=user_data["email"],
            password=user_data["password"],
            is_admin=user_data.get("is_admin", False),
        )
        self.user_repo.add(user)
        return user

    def get_user(self, user_id):
        return self.user_repo.get(user_id)

    def get_user_by_email(self, email):
        return self.user_repo.get_user_by_email(email)

    def get_all_users(self):
        return self.user_repo.get_all()

    def update_user(self, user_id, user_data):
        user = self.user_repo.get(user_id)
        if user is None:
            return None
        safe_data = {k: v for k, v in user_data.items() if k not in ("email", "password")}
        user.update_profile(safe_data)
        return user

    def admin_update_user(self, user_id, user_data):
        user = self.user_repo.get(user_id)
        if user is None:
            return None
        payload = dict(user_data)
        if "email" in payload:
            normalized = payload["email"].strip().lower()
            existing = self.get_user_by_email(normalized)
            if existing and existing.id != user_id:
                raise ValueError("Email already registered")
            payload["email"] = normalized
        user.update_profile(payload)
        return user

    def create_amenity(self, amenity_data):
        amenity = Amenity(
            name=amenity_data["name"],
            description=amenity_data.get("description", ""),
        )
        self.amenity_repo.add(amenity)
        return amenity

    def get_amenity(self, amenity_id):
        return self.amenity_repo.get(amenity_id)

    def get_all_amenities(self):
        return self.amenity_repo.get_all()

    def update_amenity(self, amenity_id, amenity_data):
        amenity = self.amenity_repo.get(amenity_id)
        if amenity is None:
            return None
        payload = dict(amenity_data)
        if "name" in payload:
            payload["name"] = Amenity._validate_name(payload["name"])
        if "description" in payload and payload["description"] is None:
            payload["description"] = ""
        amenity.update(payload)
        return amenity

    def create_place(self, place_data):
        owner = self.user_repo.get(place_data.get("owner_id"))
        if owner is None:
            raise LookupError("Owner not found")

        amenity_ids = place_data.get("amenities") or []
        resolved_amenities = []
        for amenity_id in amenity_ids:
            amenity = self.amenity_repo.get(amenity_id)
            if amenity is None:
                raise LookupError(f"Amenity not found: {amenity_id}")
            resolved_amenities.append(amenity)

        place = Place(
            title=place_data["title"],
            description=place_data.get("description", ""),
            price=place_data["price"],
            latitude=place_data["latitude"],
            longitude=place_data["longitude"],
            owner=owner,
        )
        for amenity in resolved_amenities:
            place.add_amenity(amenity)

        self.place_repo.add(place)
        return place

    def get_place(self, place_id):
        return self.place_repo.get(place_id)

    def get_all_places(self):
        return self.place_repo.get_all()

    def update_place(self, place_id, place_data):
        place = self.place_repo.get(place_id)
        if place is None:
            return None

        payload = {}
        if "title" in place_data:
            payload["title"] = Place._validate_title(place_data["title"])
        if "description" in place_data:
            payload["description"] = place_data["description"] or ""
        if "price" in place_data:
            payload["price"] = Place._validate_price(place_data["price"])
        if "latitude" in place_data:
            payload["latitude"] = Place._validate_latitude(place_data["latitude"])
        if "longitude" in place_data:
            payload["longitude"] = Place._validate_longitude(place_data["longitude"])

        if "amenities" in place_data:
            amenity_ids = place_data["amenities"] or []
            resolved_amenities = []
            for amenity_id in amenity_ids:
                amenity = self.amenity_repo.get(amenity_id)
                if amenity is None:
                    raise LookupError(f"Amenity not found: {amenity_id}")
                resolved_amenities.append(amenity)
            payload["amenities"] = resolved_amenities

        place.update(payload)
        return place

    def delete_place(self, place_id):
        place = self.place_repo.get(place_id)
        if place is None:
            return False
        review_ids = [
            r.id for r in self.review_repo.get_reviews_by_place(place_id)
        ]
        for rid in review_ids:
            self.review_repo.delete(rid)
        self.place_repo.delete(place_id)
        return True

    def create_review(self, review_data):
        user = self.user_repo.get(review_data.get("user_id"))
        if user is None:
            raise LookupError("User not found")
        place = self.place_repo.get(review_data.get("place_id"))
        if place is None:
            raise LookupError("Place not found")
        if place.owner_id == user.id:
            raise PermissionError("You cannot review your own place")
        for existing in self.review_repo.get_reviews_by_place(place.id):
            if existing.user_id == user.id:
                raise ValueError("You have already reviewed this place")

        review = Review(
            text=review_data["text"],
            rating=review_data["rating"],
            place=place,
            user=user,
        )
        self.review_repo.add(review)
        place.add_review(review)
        return review

    def get_review(self, review_id):
        return self.review_repo.get(review_id)

    def get_all_reviews(self):
        return self.review_repo.get_all()

    def get_reviews_by_place(self, place_id):
        place = self.place_repo.get(place_id)
        if place is None:
            return None
        return self.review_repo.get_reviews_by_place(place_id)

    def update_review(self, review_id, review_data):
        review = self.review_repo.get(review_id)
        if review is None:
            return None

        payload = {}
        if "text" in review_data:
            payload["text"] = Review._validate_text(review_data["text"])
        if "rating" in review_data:
            payload["rating"] = Review._validate_rating(review_data["rating"])

        review.update(payload)
        return review

    def delete_review(self, review_id):
        review = self.review_repo.get(review_id)
        if review is None:
            return False
        place = self.place_repo.get(review.place_id)
        if place is not None:
            place.remove_review(review)
        self.review_repo.delete(review_id)
        return True


shared_facade = HBnBFacade()
