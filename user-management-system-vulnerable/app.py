"""Flask application factory and CLI entrypoint."""

import logging

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import current_user, logout_user
from flask_wtf.csrf import CSRFError

from config import get_config
from extensions import bcrypt, csrf, db, login_manager

WEAK_SECRETS = {"", "dev-only-change-me", "change-this-to-a-long-random-string"}


def create_app(config_object=None):
    app = Flask(__name__)
    app.config.from_object(config_object or get_config())
    logging.basicConfig(level=logging.INFO)

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    _init_optional_mail(app)

    from models import User  # noqa: F401
    from schema import ensure_schema
    from idor_lab import idor_bp
    from admin import admin_bp
    from auth import auth_bp
    from main import main_bp
    from profile import profile_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(idor_bp)
    with app.app_context():
        ensure_schema()

    @app.before_request
    def reject_deactivated_sessions():
        if (
            current_user.is_authenticated
            and not current_user.is_active
            and request.endpoint not in {"auth.logout", "static"}
        ):
            logout_user()
            flash("This account has been deactivated. Contact an admin.", "danger")
            return redirect(url_for("auth.login"))

    @app.after_request
    def set_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["X-XSS-Protection"] = "0"
        return response

    @app.errorhandler(CSRFError)
    def csrf_error(_error):
        return render_template("errors/400.html", title="Invalid form"), 400

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("errors/403.html", title="Forbidden"), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html", title="Not found"), 404

    @app.route("/health")
    def health():
        return {"status": "ok", "database": "connected"}

    secret = app.config.get("SECRET_KEY") or ""
    if secret in WEAK_SECRETS and not app.config.get("TESTING"):
        app.logger.warning(
            "SECRET_KEY is a placeholder. Set a random value in .env before deploying."
        )

    return app


def _init_optional_mail(app):
    """Initialize Flask-Mail when it is installed and MAIL_ENABLED=True."""
    if not app.config.get("MAIL_ENABLED"):
        return
    try:
        from flask_mail import Mail
    except ImportError:
        app.logger.info(
            "MAIL_ENABLED is True but Flask-Mail is not installed; "
            "utils.email will use stdlib SMTP."
        )
        return
    Mail(app)


app = create_app()


if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False), host="127.0.0.1", port=5000)
