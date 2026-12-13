import os

from flask_jwt_extended import JWTManager
from auth import auth
from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from models import db
from routes import api
from seed import seed_database


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    CORS(app)

    db.init_app(app)

    JWTManager(app)
    app.register_blueprint(auth)

    app.register_blueprint(api)

    with app.app_context():
        db.create_all()

        if os.environ.get("SEED_DEMO_DATA", "false").lower() == "true":
            seed_database()

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            "status": "error",
            "message": "Resource not found"
        }), 404

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )