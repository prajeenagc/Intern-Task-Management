from datetime import date,datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, ConfigDict, field_validator


# Restrict task status to the supported values.
TaskStatus = Literal["PENDING", "IN_PROGRESS", "COMPLETED"]

# Restrict task priority to the supported values.
TaskPriority = Literal["LOW", "MEDIUM", "HIGH"]


# Define the fields and validation rules for creating a task.
class TaskCreate(BaseModel):
    # Require a title containing between 1 and 120 characters.
    title: str = Field(min_length=1, max_length=120)

    # Description is optional and defaults to an empty string.
    description: str = Field(default="", max_length=1000)

    # Set the initial task status to PENDING unless another valid status is provided.
    status: TaskStatus = "PENDING"

    # Set the default task priority to MEDIUM.
    priority: TaskPriority = "MEDIUM"

    # Accept dueDate as the input field name and allow it to be omitted.
    due_date: Optional[date] = Field(default=None, alias="dueDate")

    # Require the ID of the project to which the task belongs.
    project_id: str = Field(alias="projectId")

    # Allow fields to be populated using either their Python names or aliases.
    model_config = ConfigDict(populate_by_name=True)

    # Validate the task title before accepting the input.
    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        # Remove leading and trailing whitespace from the title.
        value = value.strip()

        # Reject titles that contain only whitespace.
        if not value:
            raise ValueError("Title cannot be empty")

        return value


# Define the fields that can be provided when updating an existing task.
class TaskUpdate(BaseModel):
    # All update fields are optional so clients can update only selected values.
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None

    # Accept dueDate as the input field name.
    due_date: Optional[date] = Field(default=None, alias="dueDate")

    # Allow fields to be populated using either their Python names or aliases.
    model_config = ConfigDict(populate_by_name=True)

    # Validate the title when one is provided in the update request.
    @field_validator("title")
    @classmethod
    def validate_title(cls, value):
        if value is not None:
            # Remove leading and trailing whitespace from the title.
            value = value.strip()

            # Reject a title that contains only whitespace.
            if not value:
                raise ValueError("Title cannot be empty")

        return value


# Define the structure of task data returned by the API.
class TaskResponse(BaseModel):
    id: str
    title: str
    description: str
    status: str
    priority: str

    # Use camelCase aliases for fields exposed in the API response.
    due_date: Optional[date] = Field(alias="dueDate")
    project_id: str = Field(alias="projectId")
    owner_id: str = Field(alias="ownerId")
    created_at: datetime = Field(alias="createdAt")
    updated_at: datetime = Field(alias="updatedAt")

    # Read values from SQLAlchemy model attributes and support Python field names
    # as well as their corresponding aliases.
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )