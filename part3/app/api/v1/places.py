from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields
from app.services.facade import shared_facade as facade

api = Namespace("places", description="Place operations")

amenity_summary_model = api.model(
    "PlaceAmenity",
    {
        "id": fields.String(readonly=True),
        "name": fields.String(required=True),
    },
)

owner_summary_model = api.model(
    "PlaceOwner",
    {
        "id": fields.String(readonly=True),
        "first_name": fields.String(required=True),
        "last_name": fields.String(required=True),
        "email": fields.String(required=True),
    },
)

review_summary_model = api.model(
    "PlaceReview",
    {
        "id": fields.String(readonly=True),
        "text": fields.String(required=True),
        "rating": fields.Integer(required=True),
        "user_id": fields.String(required=True),
    },
)

place_create_model = api.model(
    "PlaceCreate",
    {
        "title": fields.String(required=True),
        "description": fields.String(required=False, default=""),
        "price": fields.Float(required=True),
        "latitude": fields.Float(required=True),
        "longitude": fields.Float(required=True),
        "amenities": fields.List(fields.String, required=False, default=[]),
    },
)

place_update_model = api.model(
    "PlaceUpdate",
    {
        "title": fields.String(required=False),
        "description": fields.String(required=False),
        "price": fields.Float(required=False),
        "latitude": fields.Float(required=False),
        "longitude": fields.Float(required=False),
        "amenities": fields.List(fields.String, required=False),
    },
)

place_response_model = api.model(
    "PlaceResponse",
    {
        "id": fields.String(readonly=True),
        "title": fields.String(required=True),
        "description": fields.String(required=False),
        "price": fields.Float(required=True),
        "latitude": fields.Float(required=True),
        "longitude": fields.Float(required=True),
        "owner_id": fields.String(required=True),
        "owner": fields.Nested(owner_summary_model),
        "amenities": fields.List(fields.Nested(amenity_summary_model)),
        "reviews": fields.List(fields.Nested(review_summary_model)),
    },
)


def serialize_place(place):
    owner = place.owner
    owner_payload = None
    if owner is not None and hasattr(owner, "id"):
        owner_payload = {
            "id": owner.id,
            "first_name": owner.first_name,
            "last_name": owner.last_name,
            "email": owner.email,
        }
    return {
        "id": place.id,
        "title": place.title,
        "description": place.description,
        "price": place.price,
        "latitude": place.latitude,
        "longitude": place.longitude,
        "owner_id": place.owner_id,
        "owner": owner_payload,
        "amenities": [
            {"id": amenity.id, "name": amenity.name}
            for amenity in place.amenities
            if hasattr(amenity, "id")
        ],
        "reviews": [
            {
                "id": review.id,
                "text": review.text,
                "rating": review.rating,
                "user_id": review.user_id,
            }
            for review in place.reviews
            if hasattr(review, "id")
        ],
    }


@api.route("/")
class PlaceList(Resource):
    @jwt_required()
    @api.expect(place_create_model, validate=True)
    @api.response(201, "Place successfully created", place_response_model)
    @api.response(400, "Invalid input data")
    @api.response(404, "Owner or amenity not found")
    def post(self):
        data = dict(api.payload)
        data["owner_id"] = get_jwt_identity()
        try:
            place = facade.create_place(data)
        except LookupError as exc:
            return {"error": str(exc)}, 404
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_place(place), 201

    @api.response(200, "List of places", [place_response_model])
    def get(self):
        places = facade.get_all_places()
        return [serialize_place(place) for place in places], 200


@api.route("/<string:place_id>")
class PlaceResource(Resource):
    @api.response(200, "Place details", place_response_model)
    @api.response(404, "Place not found")
    def get(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        return serialize_place(place), 200

    @jwt_required()
    @api.expect(place_update_model, validate=True)
    @api.response(200, "Place successfully updated", place_response_model)
    @api.response(400, "Invalid input data")
    @api.response(403, "Unauthorized action")
    @api.response(404, "Place or amenity not found")
    def put(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        is_admin = get_jwt().get("is_admin", False)
        if not is_admin and place.owner_id != get_jwt_identity():
            return {"error": "Unauthorized action"}, 403
        try:
            updated = facade.update_place(place_id, api.payload)
        except LookupError as exc:
            return {"error": str(exc)}, 404
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_place(updated), 200

    @jwt_required()
    @api.response(200, "Place deleted")
    @api.response(403, "Unauthorized action")
    @api.response(404, "Place not found")
    def delete(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        is_admin = get_jwt().get("is_admin", False)
        if not is_admin and place.owner_id != get_jwt_identity():
            return {"error": "Unauthorized action"}, 403
        facade.delete_place(place_id)
        return {"message": "Place deleted successfully"}, 200


@api.route("/<string:place_id>/reviews")
class PlaceReviewList(Resource):
    @api.response(200, "List of reviews for place", [review_summary_model])
    @api.response(404, "Place not found")
    def get(self, place_id):
        place = facade.get_place(place_id)
        if not place:
            return {"error": "Place not found"}, 404
        reviews = facade.get_reviews_by_place(place_id)
        return [
            {
                "id": review.id,
                "text": review.text,
                "rating": review.rating,
                "user_id": review.user_id,
            }
            for review in reviews
        ], 200
