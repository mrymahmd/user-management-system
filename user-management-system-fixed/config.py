"""Application configuration.

SECRET_KEY and email credentials are loaded from environment variables
(see .env.example). Never hard-code production secrets in this file.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Base configuration. Override via environment variables."""

    # CHANGE THIS: generate a unique secret for every deployment.
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")

    _raw_db = os.environ.get("DATABASE_URL", f"sqlite:///{BASE_DIR / 'users.db'}")
    if _raw_db.startswith("sqlite:///") and not _raw_db.startswith("sqlite:////"):
        _path = _raw_db[len("sqlite:///"):]
        if _path and not Path(_path).is_absolute():
            _raw_db = "sqlite:///" + (BASE_DIR / _path).resolve().as_posix()
    SQLALCHEMY_DATABASE_URI = _raw_db
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True

    RESET_TOKEN_SECONDS = int(os.environ.get("RESET_TOKEN_SECONDS", 3600))
    MAX_LOGIN_ATTEMPTS = int(os.environ.get("MAX_LOGIN_ATTEMPTS", 5))
    LOCKOUT_MINUTES = int(os.environ.get("LOCKOUT_MINUTES", 15))

    # Email — placeholders until a real provider is wired in utils/email.py
    MAIL_ENABLED = os.environ.get("MAIL_ENABLED", "False").lower() in (
        "1",
        "true",
        "yes",
    )
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.example.com")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = os.environ.get("MAIL_USE_TLS", "True").lower() in (
        "1",
        "true",
        "yes",
    )
    MAIL_USE_SSL = os.environ.get("MAIL_USE_SSL", "False").lower() in (
        "1",
        "true",
        "yes",
    )
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_DEFAULT_SENDER = os.environ.get(
        "MAIL_DEFAULT_SENDER", "noreply@example.com"
    )


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    # In production the SECRET_KEY must be set explicitly.
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_SECURE = True
    REMEMBER_COOKIE_HTTPONLY = True


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SECRET_KEY = "testing-secret"


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}


def get_config():
    env = os.environ.get("FLASK_ENV", "development")
    return config_by_name.get(env, DevelopmentConfig)
