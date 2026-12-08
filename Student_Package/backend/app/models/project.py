from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


# Define the Project model used to store project information in the database.
class Project(Base):
    # Set the database table name for project records.
    __tablename__ = "projects"

    # Store a unique identifier for each project.
    id = Column(String(36), primary_key=True)

    # Store the project name, which is required.
    name = Column(String(100), nullable=False)

    # Store the project description, which defaults to an empty string.
    description = Column(Text, nullable=False, default="")

    # Define the relationship between a project and its associated tasks.
    tasks = relationship("Task", back_populates="project")
