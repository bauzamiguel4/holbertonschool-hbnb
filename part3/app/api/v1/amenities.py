from sqlalchemy.exc import IntegrityError
from app.extensions import db
from flask_jwt_extended import get_jwt, jwt_required
from flask_restx import Namespace, Resource, fields
from app.services.facade import shared_facade as facade

api = Namespace("amenities", description="Amenity operations")

amenity_input_model = api.model(
    "AmenityInput",
    {
        "name": fields.String(required=True),
        "description": fields.String(required=False, default=""),
    },
)

amenity_update_model = api.model(
    "AmenityUpdate",
    {
        "name": fields.String(required=False),
        "description": fields.String(required=False),
    },
)

amenity_response_model = api.model(
    "AmenityResponse",
    {
        "id": fields.String(readonly=True),
        "name": fields.String(required=True),
        "description": fields.String(required=False),
    },
)


def serialize_amenity(amenity):
    return {
        "id": amenity.id,
        "name": amenity.name,
        "description": amenity.description,
    }


@api.route("/")
class AmenityList(Resource):
    @jwt_required()
    @api.expect(amenity_input_model, validate=True)
    @api.response(201, "Amenity successfully created", amenity_response_model)
    @api.response(400, "Invalid input data")
    @api.response(403, "Admin privileges required")
    def post(self):
        if not get_jwt().get("is_admin", False):
            return {"error": "Admin privileges required"}, 403
        try:
            amenity = facade.create_amenity(api.payload)
        except (ValueError, IntegrityError) as exc:
            db.session.rollback()
            msg = "Amenity already exists" if isinstance(exc, IntegrityError) else str(exc)
            return {"error": msg}, 400
        return serialize_amenity(amenity), 201

    @api.response(200, "List of amenities", [amenity_response_model])
    def get(self):
        amenities = facade.get_all_amenities()
        return [serialize_amenity(amenity) for amenity in amenities], 200


@api.route("/<string:amenity_id>")
class AmenityResource(Resource):
    @api.response(200, "Amenity details", amenity_response_model)
    @api.response(404, "Amenity not found")
    def get(self, amenity_id):
        amenity = facade.get_amenity(amenity_id)
        if not amenity:
            return {"error": "Amenity not found"}, 404
        return serialize_amenity(amenity), 200

    @jwt_required()
    @api.expect(amenity_update_model, validate=True)
    @api.response(200, "Amenity successfully updated", amenity_response_model)
    @api.response(400, "Invalid input data")
    @api.response(403, "Admin privileges required")
    @api.response(404, "Amenity not found")
    def put(self, amenity_id):
        if not get_jwt().get("is_admin", False):
            return {"error": "Admin privileges required"}, 403
        amenity = facade.get_amenity(amenity_id)
        if not amenity:
            return {"error": "Amenity not found"}, 404
        try:
            updated = facade.update_amenity(amenity_id, api.payload)
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_amenity(updated), 200
