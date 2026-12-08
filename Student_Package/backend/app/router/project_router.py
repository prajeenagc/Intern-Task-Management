from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.schemas.project_schema import ProjectCreate, ProjectResponse
from app.services.project_service import create_project, get_projects


# Create the project router and group its endpoints under /projects.
router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)


# Retrieve the available projects.
# Require an authenticated user before allowing access to this endpoint.
@router.get("", response_model=list[ProjectResponse])
def read_projects(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Retrieve project records using the project service.
    return get_projects(db)


# Create a new project and return its details.
@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED
)
def add_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    # Pass the validated project data to the project service.
    return create_project(db, project_data)
