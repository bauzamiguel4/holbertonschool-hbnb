from app.models.amenity import Amenity
from app.models.place import Place
from app.models.user import User
from app.persistence.repository import InMemoryRepository


class HBnBFacade:
    def __init__(self):
        self.user_repo = InMemoryRepository()
        self.place_repo = InMemoryRepository()
        self.review_repo = InMemoryRepository()
        self.amenity_repo = InMemoryRepository()

    def create_user(self, user_data):
        password = user_data.get("password", "")
        user = User(
            first_name=user_data["first_name"],
            last_name=user_data["last_name"],
            email=user_data["email"],
            password_hash=password,
            is_admin=user_data.get("is_admin", False),
        )
        self.user_repo.add(user)
        return user

    def get_user(self, user_id):
        return self.user_repo.get(user_id)

    def get_user_by_email(self, email):
        return self.user_repo.get_by_attribute("email", email.strip().lower())

    def get_all_users(self):
        return self.user_repo.get_all()

    def update_user(self, user_id, user_data):
        user = self.user_repo.get(user_id)
        if user is None:
            return None
        payload = {k: v for k, v in user_data.items() if k != "password"}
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
        owner_id = place_data.get("owner_id")
        owner = self.user_repo.get(owner_id)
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

        if "owner_id" in place_data:
            owner = self.user_repo.get(place_data["owner_id"])
            if owner is None:
                raise LookupError("Owner not found")
            payload["owner"] = owner
            payload["owner_id"] = owner.id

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
