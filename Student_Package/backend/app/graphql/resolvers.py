from pathlib import Path

from ariadne import (
    QueryType,
    MutationType,
    ObjectType,
    make_executable_schema,
    load_schema_from_path
)
from graphql import GraphQLError
from fastapi import HTTPException
from pydantic import ValidationError

from app.schemas.task_schema import TaskCreate
from app.services.task_service import get_tasks, create_task
from app.services.project_service import get_projects


# Define the GraphQL query, mutation, and Task object types.
query = QueryType()
mutation = MutationType()
task_fields = ObjectType("Task")


# Check whether a user is authenticated before accessing protected operations.
def require_user(info):
    user = info.context.get("current_user")

    if user is None:
        raise GraphQLError(
            "Authentication required",
            extensions={"code": "UNAUTHENTICATED"}
        )

    return user


# Return the currently authenticated user's information.
@query.field("me")
def resolve_me(_, info):
    return require_user(info)


# Retrieve the projects available through the project service.
@query.field("getProjects")
def resolve_projects(_, info):
    require_user(info)
    return get_projects(info.context["db"])


# Retrieve tasks belonging to the authenticated user with pagination and optional status filtering.
@query.field("getTasks")
def resolve_tasks(_, info, limit=20, offset=0, status=None):
    current_user = require_user(info)

    # Validate pagination values to prevent invalid or excessive requests.
    if limit < 1 or limit > 100 or offset < 0:
        raise GraphQLError(
            "Invalid pagination values",
            extensions={"code": "BAD_USER_INPUT"}
        )

    # Allow only the task statuses defined by the application.
    if status is not None and status not in [
        "PENDING", "IN_PROGRESS", "COMPLETED"
    ]:
        raise GraphQLError(
            "Invalid task status",
            extensions={"code": "BAD_USER_INPUT"}
        )

    # Pass the database session, authenticated user, and filters to the service layer.
    return get_tasks(
        info.context["db"],
        current_user,
        limit,
        offset,
        status
    )


# Create a new task for the authenticated user.
@mutation.field("createTask")
def resolve_create_task(_, info, input):
    current_user = require_user(info)

    try:
        # Validate the incoming task data using the Pydantic schema.
        task_data = TaskCreate.model_validate(input)

        # Pass the validated data and authenticated user to the task service.
        return create_task(
            info.context["db"],
            task_data,
            current_user
        )

    # Return a GraphQL input error when the submitted data is invalid.
    except ValidationError as exc:
        raise GraphQLError(
            "Invalid task input",
            extensions={"code": "BAD_USER_INPUT"}
        ) from exc

    # Convert service-layer HTTP errors into GraphQL errors.
    except HTTPException as exc:
        raise GraphQLError(
            str(exc.detail),
            extensions={
                "code": "NOT_FOUND" if exc.status_code == 404
                else "BAD_USER_INPUT"
            }
        ) from exc


# Convert the task's due date into an ISO-formatted string for GraphQL responses.
@task_fields.field("dueDate")
def resolve_due_date(task, info):
    return task.due_date.isoformat() if task.due_date else None


# Return the project ID associated with the task.
@task_fields.field("projectId")
def resolve_project_id(task, info):
    return task.project_id


# Return the ID of the user who owns the task.
@task_fields.field("ownerId")
def resolve_owner_id(task, info):
    return task.owner_id


# Convert the task creation timestamp into an ISO-formatted string.
@task_fields.field("createdAt")
def resolve_created_at(task, info):
    return task.created_at.isoformat()


# Convert the task update timestamp into an ISO-formatted string.
@task_fields.field("updatedAt")
def resolve_updated_at(task, info):
    return task.updated_at.isoformat()


# Load the GraphQL type definitions from the schema.graphql file.
type_defs = load_schema_from_path(
    str(Path(__file__).with_name("schema.graphql"))
)

# Combine the type definitions and resolvers into the executable GraphQL schema.
schema = make_executable_schema(
    type_defs,
    query,
    mutation,
    task_fields
)
