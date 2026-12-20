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

    return app
