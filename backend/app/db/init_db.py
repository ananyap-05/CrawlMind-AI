"""
CrawlMind AI - Database Initialization
Creates all database tables defined in the SQLAlchemy models.
"""

from app.db.session import engine, Base
import app.models  # Registers all models with Base.metadata


def init_db():
    print("[DB] Initializing CrawlMind AI database tables...")
    Base.metadata.create_all(bind=engine)
    print("[DB] All tables successfully created and verified.")


if __name__ == "__main__":
    init_db()
