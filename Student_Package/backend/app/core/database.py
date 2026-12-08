from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

# Create the database engine using the connection URL from the application settings.
engine=create_engine(settings.DATABASE_URL)

# Create a session factory for handling database operations.
SessionLocal=sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Use one shared base class for all SQLAlchemy models.
Base=declarative_base()


# Provide a database session to routes and close it after the request is completed.
def get_db():
    db=SessionLocal()

    try:
        yield db

    finally:
        db.close()
