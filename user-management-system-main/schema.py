"""Create tables, add missing columns, and seed default departments."""

from sqlalchemy import inspect, text

from extensions import db
from models import DEFAULT_DEPARTMENTS, Department, User


def ensure_schema():
    db.create_all()
    _add_missing_user_columns()
    _seed_departments()
    _assign_unassigned_users()


def _add_missing_user_columns():
    inspector = inspect(db.engine)
    if "users" not in inspector.get_table_names():
        return
    columns = {col["name"] for col in inspector.get_columns("users")}
    if "department_id" not in columns:
        db.session.execute(text("ALTER TABLE users ADD COLUMN department_id INTEGER"))
        db.session.commit()


def _seed_departments():
    for name in DEFAULT_DEPARTMENTS:
        if Department.query.filter_by(name=name).first() is None:
            db.session.add(Department(name=name))
    db.session.commit()


def _assign_unassigned_users():
    fallback = Department.query.filter_by(name="Administration").first()
    if fallback is None:
        return
    User.query.filter(User.department_id.is_(None)).update(
        {"department_id": fallback.id}, synchronize_session=False
    )
    db.session.commit()
