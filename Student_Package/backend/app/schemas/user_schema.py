from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator


# Define the required fields and validation rules for user registration.
class UserCreate(BaseModel):
    # Require a name containing between 1 and 100 characters.
    name: str = Field(min_length=1, max_length=100)

    # Validate that the supplied email address has a valid email format.
    email: EmailStr

    # Require a password with at least 8 characters.
    password: str = Field(min_length=8)

    # Validate the user's name before accepting the registration data.
    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        # Remove leading and trailing whitespace from the name.
        value = value.strip()

        # Reject names that contain only whitespace.
        if not value:
            raise ValueError("Name cannot be empty")

        return value


# Define the fields required when a user logs in.
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# Define the user information returned by the API.
class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    role: str

    # Allow the response schema to read values directly from SQLAlchemy model attributes.
    model_config = ConfigDict(from_attributes=True)


# Define the response returned after successful authentication.
class AuthResponse(BaseModel):
    # Include the authentication token generated for the user.
    token: str

    # Include the authenticated user's public information.
    user: UserResponse