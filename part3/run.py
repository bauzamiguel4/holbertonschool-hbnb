import os
from app import create_app

env = os.getenv("FLASK_ENV", "development")
config_map = {
    "development": "config.DevelopmentConfig",
    "testing": "config.TestingConfig",
    "production": "config.ProductionConfig",
}

app = create_app(config_map.get(env, "config.DevelopmentConfig"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
