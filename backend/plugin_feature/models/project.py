from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
#represents project owned by an enterprise

class ProjectCreate(BaseModel):
    """Request model for creating a new project"""
    name: str = Field(..., min_length=1, max_length=200)


class ProjectResponse(BaseModel):
    """Response model for project creation and details"""
    project_id: str
    name: str
    client_id: str
    is_active: bool
    created_at: str
    source_files: list[str] = []
    source_urls: list[str] = []
    message: str = "Project created successfully. Store the project_id safely."


class Project(BaseModel):
    """Database model for project"""
    name: str
    project_id: str
    client_id: str  # Owner enterprise
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    source_files: list[str] = Field(default_factory=list)
    source_urls: list[str] = Field(default_factory=list)


class ProjectListItem(BaseModel):
    """Model for project list item (with masked project_id)"""
    name: str
    project_id_masked: str 
    project_id_full: str  
    is_active: bool
    created_at: str
    status: str  # "Active" or "Revoked"


class ProjectListResponse(BaseModel):
    """Response model for listing projects"""
    projects: list[ProjectListItem]
    total: int
