import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User

# Read the JWT token from the Authorization header.
bearer_scheme = HTTPBearer(auto_error=False)


# Verify the access token and retrieve the currently authenticated user.
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    # Return this error whenever authentication fails.
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"}
    )

    # Reject requests that do not provide an authorization token.
    if credentials is None:
        raise credentials_exception

    try:
        token = credentials.credentials

        # Decode the JWT using the application's secret key and configured algorithm.
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        # Extract the user ID stored in the token's subject claim.
        user_id = payload.get("sub")

        if not user_id or not isinstance(user_id, str):
            raise credentials_exception

    except jwt.InvalidTokenError:
        raise credentials_exception

    # Find the user associated with the ID stored in the token.
    user = db.query(User).filter(User.id == user_id).first()

    # Reject authentication if the user no longer exists.
    if user is None:
        raise credentials_exception

    # Return the authenticated user for use in protected operations.
    return user
