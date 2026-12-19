"""Create SQLite tables from SQLAlchemy models.

Run once (or after deleting users.db) from the project root:

    python init_db.py
"""

from app import create_app
from extensions import db


def init_database():
    app = create_app()
    with app.app_context():
        print("Database initialized.")
        print(f"  URI : {app.config['SQLALCHEMY_DATABASE_URI']}")
        print(f"  Tables: {list(db.metadata.tables.keys())}")
        for table in db.metadata.sorted_tables:
            cols = ", ".join(c.name for c in table.columns)
            print(f"    {table.name}: {cols}")


if __name__ == "__main__":
    init_database()
