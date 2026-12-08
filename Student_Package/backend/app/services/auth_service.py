from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.user_schema import UserCreate, UserLogin
from app.core.security import hash_password, verify_password, create_access_token
from app.core.id_generator import generate_id


# Register a new user and generate an authentication token.
def register_user(db: Session, user_data: UserCreate):
    # Check whether the email address is already registered.
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    # Prevent multiple accounts from being registered with the same email.
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Create a new user with a generated ID and a hashed password.
    new_user = User(
        id=generate_id(db, User, "u"),
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        role="member"
    )

    # Save the new user to the database.
    db.add(new_user)
    db.commit()

    # Refresh the object to retrieve its latest database values.
    db.refresh(new_user)

    # Generate an access token using the newly registered user's ID.
    token = create_access_token(new_user.id)

    # Return the authentication token and the registered user's information.
    return {"token": token, "user": new_user}


# Authenticate an existing user and generate an access token.
def login_user(db: Session, user_data: UserLogin):
    # Find the user account associated with the submitted email address.
    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    # Reject the login if the account does not exist or the password is incorrect.
    if not user or not verify_password(
        user_data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Generate an access token using the authenticated user's ID.
    token = create_access_token(user.id)

    # Return the token and the authenticated user's information.
    return {"token": token, "user": user}