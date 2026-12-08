from sqlalchemy.orm import Session

from app.models.project import Project
from app.schemas.project_schema import ProjectCreate
from app.core.id_generator import generate_id


# Create a new project using the validated project data.
def create_project(db: Session, project_data: ProjectCreate):
    # Generate a project ID and create the project database record.
    new_project = Project(
        id=generate_id(db, Project, "p"),
        name=project_data.name,
        description=project_data.description
    )

    # Add the new project to the database and save the changes.
    db.add(new_project)
    db.commit()

    # Refresh the object to retrieve its latest database values.
    db.refresh(new_project)

    return new_project


# Retrieve all project records from the database.
def get_projects(db: Session):
    return db.query(Project).all()