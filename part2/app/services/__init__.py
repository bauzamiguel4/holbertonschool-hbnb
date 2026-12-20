# part2/app/__init__.py
from flask import Flask
from flask_restx import Api


def create_app(config_class="config.DevelopmentConfig"):
    app = Flask(__name__)
    app.config.from_object(config_class)

    api = Api(
        app,
        version="1.0",
        title="HBnB API",
        description="HBnB Evolution REST API",
        doc="/api/v1/docs",
    )

    # Register v1 namespaces here as you add User, Amenity, Place, and Review endpoints.
    return app