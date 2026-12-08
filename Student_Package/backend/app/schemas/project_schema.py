from pydantic import BaseModel, Field, ConfigDict, field_validator


# Define the fields and validation rules for creating a new project.
class ProjectCreate(BaseModel):
    # Project names must contain between 1 and 100 characters.
    name: str = Field(min_length=1, max_length=100)

    # Description is optional and defaults to an empty string.
    # Its maximum allowed length is 1000 characters.
    description: str = Field(default="", max_length=1000)

    # Validate the project name before accepting the input.
    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        # Remove leading and trailing whitespace from the project name.
        value = value.strip()

        # Reject names that contain only whitespace.
        if not value:
            raise ValueError("Project name cannot be empty")

        return value


# Define the structure of project data returned by the API.
class ProjectResponse(BaseModel):
    id: str
    name: str
    description: str

    # Allow the response schema to read values directly from SQLAlchemy model attributes.
    model_config = ConfigDict(from_attributes=True)