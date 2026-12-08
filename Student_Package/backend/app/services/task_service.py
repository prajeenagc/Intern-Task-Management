from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.project import Project
from app.models.user import User
from app.schemas.task_schema import TaskCreate, TaskUpdate
from app.core.id_generator import generate_id


# Create a new task and associate it with the authenticated user.
def create_task(db: Session, task_data: TaskCreate, current_user: User):
    # Check whether the project provided in the request exists.
    project = db.query(Project).filter(
        Project.id == task_data.project_id
    ).first()

    # Return a 404 error if the specified project does not exist.
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )

    # Create the task using the submitted details and authenticated user's ID.
    new_task = Task(
        id=generate_id(db, Task, "t"),
        title=task_data.title,
        description=task_data.description,
        status=task_data.status,
        priority=task_data.priority,
        due_date=task_data.due_date,
        project_id=task_data.project_id,
        owner_id=current_user.id
    )

    # Save the new task to the database.
    db.add(new_task)
    db.commit()

    # Refresh the task object to retrieve its latest database values.
    db.refresh(new_task)

    return new_task


# Retrieve tasks belonging to the authenticated user.
def get_tasks(db: Session, current_user: User, limit: int = 20, offset: int = 0, task_status: str = None):
    # Start by filtering tasks using the current user's ID.
    query = db.query(Task).filter(Task.owner_id == current_user.id)

    # Apply an additional filter when a task status is provided.
    if task_status:
        query = query.filter(Task.status == task_status)

    # Apply pagination and return the matching task records.
    return query.offset(offset).limit(limit).all()


# Retrieve one task and verify that the authenticated user owns it.
def get_task(db: Session, task_id: str, current_user: User):
    # Find the task using its ID.
    task = db.query(Task).filter(Task.id == task_id).first()

    # Return a 404 error if the task does not exist.
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Prevent users from accessing tasks owned by someone else.
    if task.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot access this task"
        )

    return task


# Update an existing task after checking its ownership.
def update_task(db: Session, task_id: str, task_data: TaskUpdate, current_user: User):
    # Retrieve the task and verify that it belongs to the current user.
    task = get_task(db, task_id, current_user)

    # Extract only the fields supplied in the update request.
    update_data = task_data.model_dump(exclude_unset=True, by_alias=False)

    # Apply each supplied value to the corresponding task attribute.
    for field, value in update_data.items():
        setattr(task, field, value)

    # Save the updated task and refresh its database values.
    db.commit()
    db.refresh(task)

    return task


# Delete an existing task after checking its ownership.
def delete_task(db: Session, task_id: str, current_user: User):
    # Retrieve the task and verify that it belongs to the current user.
    task = get_task(db, task_id, current_user)

    # Remove the task from the database.
    db.delete(task)
    db.commit()

    return True