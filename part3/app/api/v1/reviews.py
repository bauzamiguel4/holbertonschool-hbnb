from flask_jwt_extended import get_jwt, get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields
from app.services.facade import shared_facade as facade

api = Namespace("reviews", description="Review operations")

review_create_model = api.model(
    "ReviewCreate",
    {
        "text": fields.String(required=True),
        "rating": fields.Integer(required=True),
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
    @jwt_required()
    @api.expect(review_create_model, validate=True)
    @api.response(201, "Review successfully created", review_response_model)
    @api.response(400, "Invalid input data or duplicate review")
    @api.response(403, "Cannot review your own place")
    @api.response(404, "User or place not found")
    def post(self):
        data = dict(api.payload)
        data["user_id"] = get_jwt_identity()
        try:
            review = facade.create_review(data)
        except LookupError as exc:
            return {"error": str(exc)}, 404
        except PermissionError as exc:
            return {"error": str(exc)}, 403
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

    @jwt_required()
    @api.expect(review_update_model, validate=True)
    @api.response(200, "Review successfully updated", review_response_model)
    @api.response(400, "Invalid input data")
    @api.response(403, "Unauthorized action")
    @api.response(404, "Review not found")
    def put(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {"error": "Review not found"}, 404
        is_admin = get_jwt().get("is_admin", False)
        if not is_admin and review.user_id != get_jwt_identity():
            return {"error": "Unauthorized action"}, 403
        try:
            updated = facade.update_review(review_id, api.payload)
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_review(updated), 200

    @jwt_required()
    @api.response(200, "Review deleted")
    @api.response(403, "Unauthorized action")
    @api.response(404, "Review not found")
    def delete(self, review_id):
        review = facade.get_review(review_id)
        if not review:
            return {"error": "Review not found"}, 404
        is_admin = get_jwt().get("is_admin", False)
        if not is_admin and review.user_id != get_jwt_identity():
            return {"error": "Unauthorized action"}, 403
        facade.delete_review(review_id)
        return {"message": "Review deleted successfully"}, 200
