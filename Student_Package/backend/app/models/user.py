from sqlalchemy import Column, String
from sqlalchemy.orm import relationship

from app.core.database import Base


# Define the User model used to store registered user information.
class User(Base):
    # Set the database table name for user records.
    __tablename__ = "users"

    # Store a unique identifier for each user.
    id = Column(String(36), primary_key=True)

    # Store the user's name.
    name = Column(String(100), nullable=False)

    # Store the user's email address, ensuring each email is unique.
    email = Column(String(255), unique=True, index=True, nullable=False)

    # Store the hashed password instead of the original password.
    password_hash = Column(String(255), nullable=False)

    # Store the user's role, which defaults to member.
    role = Column(String(50), default="member", nullable=False)

    # Define the relationship between a user and their tasks.
    # Delete tasks associated with the user when the user is deleted.
    tasks = relationship(
        "Task",
        back_populates="owner",
        cascade="all, delete-orphan"
    )
