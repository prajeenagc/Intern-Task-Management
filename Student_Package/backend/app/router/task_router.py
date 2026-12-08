from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.task_schema import TaskCreate, TaskUpdate, TaskResponse
from app.services.task_service import (
    create_task,
    get_tasks,
    get_task,
    update_task,
    delete_task
)


# Create the task router and group all task endpoints under /tasks.
router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


# Retrieve tasks with optional pagination and status filtering.
# An authenticated user is required to access this endpoint.
@router.get("", response_model=list[TaskResponse])
def read_tasks(
    # Limit controls the maximum number of tasks returned in one request.
    limit: int = Query(default=20, ge=1, le=100),
    # Offset determines how many records to skip before returning results.
    offset: int = Query(default=0, ge=0),
    # Allow clients to filter tasks by their status using the status query parameter.
    task_status: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Pass the database session, authenticated user, and filter options to the service.
    return get_tasks(
        db,
        current_user,
        limit,
        offset,
        task_status
    )


# Create a new task and return the created task with HTTP 201 status.
@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def add_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Pass the task details and authenticated user to the task service.
    return create_task(db, task_data, current_user)


# Retrieve a specific task using its ID.
@router.get("/{task_id}", response_model=TaskResponse)
def read_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # The service handles retrieving the task for the authenticated user.
    return get_task(db, task_id, current_user)


# Update the details of an existing task.
@router.put("/{task_id}", response_model=TaskResponse)
def edit_task(
    task_id: str,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Pass the task ID, updated data, and authenticated user to the service.
    return update_task(db, task_id, task_data, current_user)


# Delete an existing task using its ID.
@router.delete("/{task_id}")
def remove_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # The service handles the deletion for the authenticated user.
    return delete_task(db, task_id, current_user)