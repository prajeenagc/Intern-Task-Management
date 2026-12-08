from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user_schema import (
    UserCreate,
    UserLogin,
    AuthResponse
)
from app.services.auth_service import register_user, login_user


# Create the authentication router and group its endpoints under /auth.
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# Register a new user and return the authentication response.
@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # Pass the validated registration data to the authentication service.
    return register_user(db, user_data)


# Authenticate an existing user and return an access token.
@router.post(
    "/login",
    response_model=AuthResponse
)
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    # Pass the login credentials to the authentication service for verification.
    return login_user(db, user_data)
