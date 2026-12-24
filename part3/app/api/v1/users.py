from flask_jwt_extended import get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields
from app.services.facade import shared_facade as facade

api = Namespace("users", description="User operations")

user_create_model = api.model(
    "UserCreate",
    {
        "first_name": fields.String(required=True),
        "last_name": fields.String(required=True),
        "email": fields.String(required=True),
        "password": fields.String(required=True),
        "is_admin": fields.Boolean(required=False, default=False),
    },
)

user_update_model = api.model(
    "UserUpdate",
    {
        "first_name": fields.String(required=False),
        "last_name": fields.String(required=False),
        "email": fields.String(required=False),
        "password": fields.String(required=False),
    },
)

user_response_model = api.model(
    "UserResponse",
    {
        "id": fields.String(readonly=True),
        "first_name": fields.String(required=True),
        "last_name": fields.String(required=True),
        "email": fields.String(required=True),
    },
)


def serialize_user(user):
    return {
        "id": user.id,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "email": user.email,
    }


@api.route("/")
class UserList(Resource):
    @api.expect(user_create_model, validate=True)
    @api.response(201, "User successfully created", user_response_model)
    @api.response(400, "Invalid input data or email already registered")
    def post(self):
        data = api.payload
        email = data.get("email", "").strip().lower()
        if facade.get_user_by_email(email):
            return {"error": "Email already registered"}, 400
        try:
            user = facade.create_user(data)
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_user(user), 201

    @api.response(200, "List of users", [user_response_model])
    def get(self):
        users = facade.get_all_users()
        return [serialize_user(user) for user in users], 200


@api.route("/<string:user_id>")
class UserResource(Resource):
    @api.response(200, "User details", user_response_model)
    @api.response(404, "User not found")
    def get(self, user_id):
        user = facade.get_user(user_id)
        if not user:
            return {"error": "User not found"}, 404
        return serialize_user(user), 200

    @jwt_required()
    @api.expect(user_update_model, validate=True)
    @api.response(200, "User successfully updated", user_response_model)
    @api.response(400, "Invalid input data or email already registered")
    @api.response(403, "Unauthorized action")
    @api.response(404, "User not found")
    def put(self, user_id):
        current_user_id = get_jwt_identity()
        if current_user_id != user_id:
            return {"error": "Unauthorized action"}, 403
        user = facade.get_user(user_id)
        if not user:
            return {"error": "User not found"}, 404
        data = api.payload
        if "email" in data:
            normalized_email = data["email"].strip().lower()
            existing = facade.get_user_by_email(normalized_email)
            if existing and existing.id != user_id:
                return {"error": "Email already registered"}, 400
        try:
            updated = facade.update_user(user_id, data)
        except ValueError as exc:
            return {"error": str(exc)}, 400
        return serialize_user(updated), 200
