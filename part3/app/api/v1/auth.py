from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from flask_restx import Namespace, Resource, fields
from app.services.facade import shared_facade as facade

api = Namespace("auth", description="Authentication operations")

login_model = api.model(
    "Login",
    {
        "email": fields.String(required=True),
        "password": fields.String(required=True),
    },
)

token_response_model = api.model(
    "TokenResponse",
    {
        "access_token": fields.String(required=True),
    },
)


@api.route("/login")
class Login(Resource):
    @api.expect(login_model, validate=True)
    @api.response(200, "Authentication successful", token_response_model)
    @api.response(401, "Invalid credentials")
    def post(self):
        data = api.payload
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        user = facade.get_user_by_email(email)
        if not user or not user.verify_password(password):
            return {"error": "Invalid credentials"}, 401
        access_token = create_access_token(
            identity=user.id,
            additional_claims={"is_admin": user.is_admin},
        )
        return {"access_token": access_token}, 200


@api.route("/protected")
class Protected(Resource):
    @jwt_required()
    @api.response(200, "Authenticated user identity")
    def get(self):
        current_user_id = get_jwt_identity()
        return {"id": current_user_id}, 200
