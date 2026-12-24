from flask_restx import Namespace, Resource, fields
from app.api.v1.places import facade as places_facade
from app.services.facade import HBnBFacade

api = Namespace("reviews", description="Review operations")
facade = HBnBFacade()
facade.user_repo = places_facade.user_repo
facade.place_repo = places_facade.place_repo
facade.amenity_repo = places_facade.amenity_repo

review_create_model = api.model(
    "ReviewCreate",
    {
        "text": fields.String(required=True),
        "rating": fields.Integer(required=True),
        "user_id": fields.String(required=True),
        "place_id": fields.String(required=True),
    },
)

review_update_model = api.model(
    "ReviewUpdate",
    {
        "text": fields.String(required=False),
        "rating": fields.Integer(required=False),
    },
)

review_response_model = api.model(
    "ReviewResponse",
    {
        "id": fields.String(readonly=True),
        "text": fields.String(required=True),
        "rating": fields.Integer(required=True),
        "user_id": fields.String(required=True),
        "place_id": fields.String(required=True),
    },
)


def serialize_review(review):
    return {
        "id": review.id,
        "text": review.text,
        "rating": review.rating,
        "user_id": review.user_id,
        "place_id": review.place_id,
    }


@api.route("/")
class ReviewList(Resource):
    @api.expect(review_create_model, validate=True)
    @api.response(201, "Review successfully created", review_response_model)
    @api.response(400, "Invalid input data")
    @api.response(404, "User or place not found")
    def post(self):
        try:
            review = facade.create_review(api.payload)
        except LookupError as exc:
            return {"error": str(exc)}, 404
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_review(review), 201

    @api.response(200, "List of reviews", [review_response_model])
    def get(self):
        reviews = facade.get_all_reviews()
        return [serialize_review(review) for review in reviews], 200


@api.route("/<string:review_id>")
class ReviewResource(Resource):
    @api.response(200, "Review details", review_response_model)
    @api.response(404, "Review not found")
    def get(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {"error": "Review not found"}, 404
        return serialize_review(review), 200

    @api.expect(review_update_model, validate=True)
    @api.response(200, "Review successfully updated", review_response_model)
    @api.response(400, "Invalid input data")
    @api.response(404, "Review not found")
    def put(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {"error": "Review not found"}, 404
        try:
            updated = facade.update_review(review_id, api.payload)
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_review(updated), 200

    @api.response(200, "Review deleted")
    @api.response(404, "Review not found")
    def delete(self, review_id):
        deleted = facade.delete_review(review_id)
        if not deleted:
            return {"error": "Review not found"}, 404
        return {"message": "Review deleted successfully"}, 200
