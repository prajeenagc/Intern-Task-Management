from sqlalchemy import (
    Column, String, Text, Date, DateTime,
    ForeignKey, CheckConstraint, func
)
from sqlalchemy.orm import relationship

from app.core.database import Base


# Define the Task model used to store task information in the database.
class Task(Base):
    # Set the database table name for task records.
    __tablename__ = "tasks"

    # Store a unique identifier for each task.
    id = Column(String(36), primary_key=True)

    # Store the task title, which is required.
    title = Column(String(120), nullable=False)

    # Store the task description, defaulting to an empty string.
    description = Column(Text, nullable=False, default="")

    # Store the task status, which defaults to PENDING.
    status = Column(String(20), nullable=False, default="PENDING")

    # Store the task priority, which defaults to MEDIUM.
    priority = Column(String(20), nullable=False, default="MEDIUM")

    # Store the optional deadline for completing the task.
    due_date = Column(Date, nullable=True)

    # Link each task to its associated project and owner.
    project_id = Column(String(36), ForeignKey("projects.id"), nullable=False)
    owner_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Automatically record when the task is created.
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Automatically record when the task is updated.
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    # Define relationships with the user who owns the task and its project.
    owner = relationship("User", back_populates="tasks")
    project = relationship("Project", back_populates="tasks")

    # Restrict task status and priority to the values allowed by the application.
    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING', 'IN_PROGRESS', 'COMPLETED')",
            name="check_task_status"
        ),
        CheckConstraint(
            "priority IN ('LOW', 'MEDIUM', 'HIGH')",
            name="check_task_priority"
        ),
    )
