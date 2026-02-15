from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID, uuid4
from datetime import datetime

app = FastAPI()


# 2. Pydantic Model

# This is a "Create" model to ensure the client can't supply 'id' or 'created_at'.

class ProjectCreate(BaseModel):
    title: str
    description: str
    engineer: str
    status: str

# The main Project model which includes id and created_at which are auto-generated.

class Project(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=datetime.now)
    title: str
    description: str
    engineer: str
    status: str

# 3. Data Storage (In-Memory)

projects_db: List[Project] = []


# 4. Endpoints


@app.get("/")
def read_root():
    return {"message": "Welcome to the Engineering Project API"}


@app.get("/projects", response_model=List[Project], status_code=status.HTTP_200_OK)
def get_all_projects():
    """
    Returns all stored projects.
    Returns an empty list if no data exists.
    """
    return projects_db

# POST Endpoint
@app.post("/projects", response_model=Project, status_code=status.HTTP_201_CREATED)
def create_project(project_in: ProjectCreate):
    """
    Accepts JSON body (title, description, engineer, status).
    Auto-generates ID and created_at.
    Stores the project in the list and returns it.
    """
    # Create a new Project instance using the input data
    
    new_project = Project(
        title=project_in.title,
        description=project_in.description,
        engineer=project_in.engineer,
        status=project_in.status
    )
    
    projects_db.append(new_project)
    return new_project

# GET by ID Endpoint
@app.get("/projects/{project_id}", response_model=Project, status_code=status.HTTP_200_OK)
def get_project_by_id(project_id: UUID):
    """
    Uses path parameter for ID.
    Returns the correct project or 404 if not found.
    """
    for project in projects_db:
        if project.id == project_id:
            return project
    
    # If loop finishes without returning, the ID doesn't exist
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail=f"Project with ID {project_id} not found"
    )

# GET by Date Range

@app.get("/projects/filter/date", response_model=List[Project])
def filter_projects_by_date(
    start_date: datetime, 
    end_date: datetime
):
    """
    Filters projects by created_at range.
    Uses ISO 8601 format (e.g., 2026-02-15T10:00:00).
    """
    filtered_projects = []
    
    for project in projects_db:
        # Check if project date is within the range (inclusive)
        if start_date <= project.created_at <= end_date:
            filtered_projects.append(project)
            
    return filtered_projects

