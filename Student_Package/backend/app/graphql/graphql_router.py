from ariadne.asgi import GraphQL
from fastapi import HTTPException

from app.graphql.resolvers import schema
from app.core.database import SessionLocal
from app.core.dependencies import get_current_user
from fastapi.security import HTTPAuthorizationCredentials


# Create a database session and identify the authenticated user for each GraphQL request.
async def get_graphql_context(request, data):
    # Open a database session for the current GraphQL request.
    db = SessionLocal()
    request.state.graphql_db = db

    current_user = None

    # Read the Authorization header to check whether a Bearer token was provided.
    authorization = request.headers.get("Authorization", "")

    if authorization.startswith("Bearer "):
        token = authorization[7:].strip()

        # Prepare the token in the format expected by the authentication dependency.
        credentials = HTTPAuthorizationCredentials(
            scheme="Bearer",
            credentials=token
        )

        try:
            # Validate the token and retrieve the authenticated user.
            current_user = get_current_user(
                credentials=credentials,
                db=db
            )
        # Allow the GraphQL request to continue without an authenticated user.
        except HTTPException:
            current_user = None

    # Make the request, database session, and current user available to resolvers.
    return {
        "request": request,
        "db": db,
        "current_user": current_user
    }


# Configure the Ariadne GraphQL application using the existing schema and context.
graphql_app = GraphQL(
    schema,
    context_value=get_graphql_context,
    debug=True
)
