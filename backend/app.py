import os
import logging
from utils.schema_sync import sync_schema
from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from extensions import db, login_manager, limiter
from models import User


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Never let internal exceptions/stack traces leak to the client.
    app.config["PROPAGATE_EXCEPTIONS"] = False
    logging.basicConfig(level=logging.INFO)

    os.makedirs(os.path.join(os.path.dirname(__file__), "instance"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    limiter.init_app(app)

    # Restrict CORS to explicitly allowed origins only - never "*" - and only
    # the API surface needs it, not the whole app.
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["ALLOWED_ORIGINS"]}},
        supports_credentials=True,
    )

    login_manager.login_view = None  # API-only; unauthenticated hits return JSON, not a redirect

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({"error": "Please log in to continue."}), 401

    from routes.auth import auth_bp
    from routes.skills import skills_bp
    from routes.analyze import analyze_bp
    from routes.history import history_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(skills_bp)
    app.register_blueprint(analyze_bp)
    app.register_blueprint(history_bp)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"}), 200

    # --- Generic, safe error handlers: never expose stack traces or internals ---
    @app.errorhandler(413)
    def too_large(_e):
        return jsonify({"error": "File is too large. Maximum size is 5MB."}), 413

    @app.errorhandler(429)
    def rate_limited(_e):
        return jsonify({"error": "Too many requests. Please slow down and try again shortly."}), 429

    @app.errorhandler(404)
    def not_found(_e):
        return jsonify({"error": "Not found."}), 404

    @app.errorhandler(Exception)
    def handle_unexpected(e):
        app.logger.exception("Unhandled exception")
        return jsonify({"error": "Something went wrong on our end. Please try again."}), 500

    with app.app_context():
        db.create_all()
        sync_schema(db)
    return app


app = create_app()

if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=debug_mode)
