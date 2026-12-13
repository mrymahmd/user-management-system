"""Create a default admin account.

    python seed.py

Default credentials (change immediately after first login):
    username: admin
    email:    admin@example.com
    password: ChangeMe!Admin1
"""

import sys

from app import create_app
from extensions import db
from models import Department, User

DEFAULT_USERNAME = "admin"
DEFAULT_EMAIL = "admin@example.com"
DEFAULT_PASSWORD = "ChangeMe!Admin1"


def seed_admin():
    app = create_app()
    with app.app_context():
        db.create_all()
        existing = User.query.filter(
            (User.username == DEFAULT_USERNAME) | (User.email == DEFAULT_EMAIL)
        ).first()
        if existing:
            print(f"Admin already exists: {existing.username} <{existing.email}>")
            print("No changes made.")
            return 0

        admin_dept = Department.query.filter_by(name="Administration").first()
        admin = User(
            name="Administrator",
            email=DEFAULT_EMAIL,
            username=DEFAULT_USERNAME,
            role="admin",
            is_active=True,
            department_id=admin_dept.id if admin_dept else None,
        )
        admin.set_password(DEFAULT_PASSWORD)
        db.session.add(admin)
        db.session.commit()
        print("Default admin created.")
        print(f"  username: {DEFAULT_USERNAME}")
        print(f"  email:    {DEFAULT_EMAIL}")
        print(f"  password: {DEFAULT_PASSWORD}")
        print("Change this password after first login.")
        return 0


if __name__ == "__main__":
    sys.exit(seed_admin())
