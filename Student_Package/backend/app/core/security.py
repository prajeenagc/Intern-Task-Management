import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings


# Hash the user's password before storing it in the database.
def hash_password(password: str) -> str:
    # Generate a random salt so identical passwords produce different hashes.
    salt = secrets.token_hex(16)

    # Use PBKDF2 with SHA-256 to derive a secure password hash.
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    # Store the salt and password hash together for later verification.
    return f"{salt}${password_hash}"


# Check whether the provided password matches the stored password hash.
def verify_password(password: str, stored_hash: str) -> bool:
    try:
        # Separate the original salt from the stored password hash.
        salt, password_hash = stored_hash.split("$")

        # Hash the submitted password using the same salt and settings.
        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        ).hex()

        # Compare hashes securely to avoid timing-based comparison attacks.
        return hmac.compare_digest(new_hash, password_hash)

    # Return False if the stored hash has an invalid format.
    except ValueError:
        return False


# Generate a JWT access token for the authenticated user.
def create_access_token(user_id: str) -> str:
    # Set the token expiration time using the configured duration.
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    # Include the user's ID and token expiration in the JWT payload.
    payload = {
        "sub": user_id,
        "exp": expire
    }

    # Sign the token using the application's secret key and configured algorithm.
    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
