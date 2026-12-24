import unittest
from app import create_app
from app.services.facade import shared_facade


class TestHBnBAPI(unittest.TestCase):
    def setUp(self):
        shared_facade.user_repo._storage.clear()
        shared_facade.amenity_repo._storage.clear()
        shared_facade.place_repo._storage.clear()
        shared_facade.review_repo._storage.clear()
        self.app = create_app()
        self.client = self.app.test_client()

    def _create_user(self, email="ada@example.com"):
        res = self.client.post(
            "/api/v1/users/",
            json={
                "first_name": "Ada",
                "last_name": "Lovelace",
                "email": email,
                "password": "secret",
            },
        )
        self.assertEqual(res.status_code, 201)
        return res.get_json()

    def _create_amenity(self, name="Wi-Fi"):
        res = self.client.post(
            "/api/v1/amenities/",
            json={"name": name, "description": "High-speed"},
        )
        self.assertEqual(res.status_code, 201)
        return res.get_json()

    def _create_place(self, owner_id, amenity_ids=None):
        res = self.client.post(
            "/api/v1/places/",
            json={
                "title": "Condado Loft",
                "description": "Ocean breeze",
                "price": 150.0,
                "latitude": 18.456,
                "longitude": -66.074,
                "owner_id": owner_id,
                "amenities": amenity_ids or [],
            },
        )
        self.assertEqual(res.status_code, 201)
        return res.get_json()

    def test_user_crud_and_password_omitted(self):
        created = self._create_user()
        uid = created["id"]
        self.assertNotIn("password", created)
        self.assertNotIn("password_hash", created)

        dup = self.client.post(
            "/api/v1/users/",
            json={
                "first_name": "Ada",
                "last_name": "Two",
                "email": "ada@example.com",
                "password": "secret",
            },
        )
        self.assertEqual(dup.status_code, 400)

        listed = self.client.get("/api/v1/users/")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.get_json()), 1)

        fetched = self.client.get(f"/api/v1/users/{uid}")
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(self.client.get("/api/v1/users/missing").status_code, 404)

        updated = self.client.put(
            f"/api/v1/users/{uid}",
            json={"first_name": "Grace"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["first_name"], "Grace")

    def test_amenity_crud_and_validation(self):
        created = self._create_amenity()
        aid = created["id"]

        bad = self.client.post("/api/v1/amenities/", json={"name": "   "})
        self.assertEqual(bad.status_code, 400)

        self.assertEqual(self.client.get("/api/v1/amenities/").status_code, 200)
        self.assertEqual(self.client.get(f"/api/v1/amenities/{aid}").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/amenities/missing").status_code, 404)

        updated = self.client.put(
            f"/api/v1/amenities/{aid}",
            json={"name": "Fiber Wi-Fi"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["name"], "Fiber Wi-Fi")

    def test_place_crud_relations_and_validation(self):
        user = self._create_user()
        amenity = self._create_amenity()
        place = self._create_place(user["id"], [amenity["id"]])
        pid = place["id"]

        self.assertEqual(place["owner"]["first_name"], "Ada")
        self.assertEqual(place["amenities"][0]["id"], amenity["id"])

        bad_owner = self.client.post(
            "/api/v1/places/",
            json={
                "title": "Ghost Place",
                "price": 100.0,
                "latitude": 18.4,
                "longitude": -66.1,
                "owner_id": "missing",
            },
        )
        self.assertEqual(bad_owner.status_code, 404)

        bad_coords = self.client.post(
            "/api/v1/places/",
            json={
                "title": "Bad Place",
                "price": -10.0,
                "latitude": 120.0,
                "longitude": -66.1,
                "owner_id": user["id"],
            },
        )
        self.assertEqual(bad_coords.status_code, 400)

        updated = self.client.put(f"/api/v1/places/{pid}", json={"price": 200.0})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["price"], 200.0)

    def test_review_crud_place_link_and_delete(self):
        user = self._create_user()
        place = self._create_place(user["id"])
        pid = place["id"]

        bad_rating = self.client.post(
            "/api/v1/reviews/",
            json={
                "text": "Nope",
                "rating": 9,
                "user_id": user["id"],
                "place_id": pid,
            },
        )
        self.assertEqual(bad_rating.status_code, 400)

        created = self.client.post(
            "/api/v1/reviews/",
            json={
                "text": "Great stay",
                "rating": 5,
                "user_id": user["id"],
                "place_id": pid,
            },
        )
        self.assertEqual(created.status_code, 201)
        rid = created.get_json()["id"]

        by_place = self.client.get(f"/api/v1/places/{pid}/reviews")
        self.assertEqual(by_place.status_code, 200)
        self.assertEqual(len(by_place.get_json()), 1)

        place_detail = self.client.get(f"/api/v1/places/{pid}").get_json()
        self.assertEqual(len(place_detail["reviews"]), 1)

        updated = self.client.put(
            f"/api/v1/reviews/{rid}",
            json={"rating": 4, "text": "Solid spot"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["rating"], 4)

        deleted = self.client.delete(f"/api/v1/reviews/{rid}")
        self.assertEqual(deleted.status_code, 200)
        self.assertEqual(self.client.get(f"/api/v1/reviews/{rid}").status_code, 404)
        self.assertEqual(self.client.get(f"/api/v1/places/{pid}/reviews").get_json(), [])


if __name__ == "__main__":
    unittest.main()
