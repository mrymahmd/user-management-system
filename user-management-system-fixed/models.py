"""SQLAlchemy models for the User Management System."""

from datetime import datetime, timedelta, timezone

from flask import current_app
from flask_login import UserMixin
from itsdangerous import BadData, URLSafeTimedSerializer

from extensions import bcrypt, db, login_manager

ROLES = ("user", "admin")

DEFAULT_DEPARTMENTS = (
    "Administration",
    "Engineering",
    "Finance",
    "Human Resources",
    "IT",
    "Marketing",
    "Operations",
    "Sales",
)


def utcnow():
    return datetime.now(timezone.utc)


class Department(db.Model):
    """Organization unit that groups users."""

    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

    users = db.relationship("User", back_populates="department")

    def __repr__(self):
        return f"<Department {self.name}>"


class User(UserMixin, db.Model):
    """Registered application user.

    Schema (users):
        id, name, email, username, password_hash, role, is_active,
        created_at, last_login, department_id

    Extra columns support lockout and are not exposed in public APIs:
        failed_login_attempts, lockout_until
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    department_id = db.Column(
        db.Integer, db.ForeignKey("departments.id"), nullable=True, index=True
    )

    failed_login_attempts = db.Column(db.Integer, nullable=False, default=0)
    lockout_until = db.Column(db.DateTime, nullable=True)

    department = db.relationship("Department", back_populates="users")

    @property
    def department_name(self):
        return self.department.name if self.department else "Unassigned"

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"

    # --- password helpers -------------------------------------------------

    def set_password(self, password: str) -> None:
        """Hash and store a bcrypt password. Never store plaintext."""
        self.password_hash = bcrypt.generate_password_hash(password).decode(
            "utf-8"
        )

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    # --- roles ------------------------------------------------------------

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    # --- login lockout ----------------------------------------------------

    def is_locked(self) -> bool:
        if self.lockout_until is None:
            return False
        until = self.lockout_until
        if until.tzinfo is None:
            until = until.replace(tzinfo=timezone.utc)
        return utcnow() < until

    def register_failed_login(self) -> None:
        self.failed_login_attempts += 1
        max_attempts = current_app.config["MAX_LOGIN_ATTEMPTS"]
        if self.failed_login_attempts >= max_attempts:
            minutes = current_app.config["LOCKOUT_MINUTES"]
            self.lockout_until = utcnow() + timedelta(minutes=minutes)

    def register_successful_login(self) -> None:
        self.failed_login_attempts = 0
        self.lockout_until = None
        self.last_login = utcnow()

    # --- password-reset tokens (itsdangerous, time-limited) ---------------

    def generate_reset_token(self) -> str:
        serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
        return serializer.dumps(self.email, salt="password-reset")

    @staticmethod
    def verify_reset_token(token: str):
        serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
        max_age = current_app.config["RESET_TOKEN_SECONDS"]
        try:
            email = serializer.loads(
                token, salt="password-reset", max_age=max_age
            )
        except BadData:
            return None
        return User.query.filter_by(email=email).first()


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
