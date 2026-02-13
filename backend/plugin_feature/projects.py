#handles project creation, listing, and revocation
from fastapi import APIRouter, HTTPException, Header, status
from pydantic import BaseModel
import uuid
from datetime import datetime
from typing import Optional

from .models.project import (
    ProjectCreate,
    ProjectResponse,
    ProjectListResponse,
    ProjectListItem,
    Project
)
from .auth import verify_credentials
from model.plugin_db import (
    get_projects,
    get_project,
    create_project,
    update_project_status,
    check_project_ownership,
    get_projects_by_user
)

router = APIRouter()


def generate_project_id() -> str:
    """Generate a unique project ID"""
    return f"proj_{uuid.uuid4().hex}"


def mask_project_id(project_id: str) -> str:
    """Mask project ID for display (show first 8 chars + ...)"""
    if len(project_id) <= 8:
        return project_id
    return project_id[:8] + "..."


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_new_project(
    request: ProjectCreate,
    x_client_id: str = Header(..., alias="X-Client-ID"),
    x_client_secret: str = Header(..., alias="X-Client-Secret")
):
    """
    Create a new project for an enterprise
    Requires client credentials in headers
    Returns project details including project_id (one-time view)
    """
    # Verify credentials
    if not verify_credentials(x_client_id, x_client_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )
    
    # Generate project ID
    project_id = generate_project_id()
    
    # Create project document
    project_data = {
        "name": request.name,
        "project_id": project_id,
        "client_id": x_client_id,
        "is_active": True,
        "created_at": datetime.utcnow()
    }
    
    # Save to database
    success = create_project(project_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create project"
        )
    
    return ProjectResponse(
        project_id=project_id,
        name=request.name,
        client_id=x_client_id,
        is_active=True,
        created_at=project_data["created_at"].isoformat()
    )


@router.get("/projects", response_model=ProjectListResponse)
async def list_projects(
    x_client_id: str = Header(..., alias="X-Client-ID"),
    x_client_secret: str = Header(..., alias="X-Client-Secret")
):
    """
    List all projects for an enterprise
    Requires client credentials in headers
    Returns list with masked project IDs
    """
    # Verify credentials
    if not verify_credentials(x_client_id, x_client_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )
    
    # Fetch projects
    projects = get_projects(x_client_id)
    
    # Format response with masked IDs
    project_items = []
    for project in projects:
        project_items.append(ProjectListItem(
            name=project["name"],
            project_id_masked=mask_project_id(project["project_id"]),
            project_id_full=project["project_id"],
            is_active=project.get("is_active", True),
            created_at=project["created_at"].isoformat() if isinstance(project["created_at"], datetime) else project["created_at"],
            status="Active" if project.get("is_active", True) else "Revoked"
        ))
    
    return ProjectListResponse(
        projects=project_items,
        total=len(project_items)
    )




class UserProjectsRequest(BaseModel):
    """Request model for fetching projects by user ID"""
    user_id: str


@router.post("/projects/by-user", response_model=ProjectListResponse)
async def list_user_projects(request: UserProjectsRequest):
    """
    List all projects for a specific user ID
    Uses POST with JSON body for security (avoids exposing user_id in URL)
    Used for dashboard display when client secret is not available in session
    """
    # Fetch projects linked to the user's enterprise
    projects = get_projects_by_user(request.user_id)
    
    # Format response
    project_items = []
    for project in projects:
        project_items.append(ProjectListItem(
            name=project["name"],
            project_id_masked=mask_project_id(project["project_id"]),
            project_id_full=project["project_id"],
            is_active=project.get("is_active", True),
            created_at=project["created_at"].isoformat() if isinstance(project["created_at"], datetime) else project["created_at"],
            status="Active" if project.get("is_active", True) else "Revoked"
        ))
    
    return ProjectListResponse(
        projects=project_items,
        total=len(project_items)
    )


class UserProjectSourcesRequest(BaseModel):
    """Request model for fetching project sources by user ID"""
    user_id: str
    project_id: str


@router.post("/projects/sources-by-user")
async def get_project_sources_by_user(request: UserProjectSourcesRequest):
    """
    Get project sources (files/URLs) by user ID and project ID
    Uses POST with JSON body for security (avoids exposing user_id in URL)
    """
    # First get user's enterprise to verify ownership
    from model.plugin_db import get_enterprise_by_user
    enterprise = get_enterprise_by_user(request.user_id)
    
    if not enterprise:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No organization found for this user"
        )
    
    # Check if project belongs to user's enterprise
    project = get_project(request.project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    if project.get("client_id") != enterprise.get("client_id"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return {
        "project_id": project["project_id"],
        "name": project["name"],
        "source_files": project.get("source_files", []),
        "source_urls": project.get("source_urls", [])
    }


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project_details(
    project_id: str,
    x_client_id: str = Header(..., alias="X-Client-ID"),
    x_client_secret: str = Header(..., alias="X-Client-Secret")
):
    """
    Get details for a specific project
    Requires client credentials and ownership check
    """
    # Verify credentials
    if not verify_credentials(x_client_id, x_client_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )
    
    # Check if project exists and verify ownership
    if not check_project_ownership(project_id, x_client_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found or access denied"
        )
    
    project = get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return ProjectResponse(
        project_id=project["project_id"],
        name=project["name"],
        client_id=project["client_id"],
        is_active=project.get("is_active", True),
        created_at=project["created_at"].isoformat() if isinstance(project["created_at"], datetime) else project["created_at"],
        source_files=project.get("source_files", []),
        source_urls=project.get("source_urls", [])
    )


@router.patch("/projects/{project_id}/revoke")
async def revoke_project(
    project_id: str,
    x_client_id: str = Header(..., alias="X-Client-ID"),
    x_client_secret: str = Header(..., alias="X-Client-Secret")
):
    """
    Revoke/deactivate a project
    Requires client credentials in headers
    Verifies project ownership before revoking
    """
    # Verify credentials
    if not verify_credentials(x_client_id, x_client_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )
    
    # Check if project exists
    project = get_project(project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Verify ownership
    if not check_project_ownership(project_id, x_client_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to revoke this project"
        )
    
    # Update status
    success = update_project_status(project_id, False)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to revoke project"
        )
    
    return {
        "message": "Project revoked successfully",
        "project_id": project_id,
        "status": "Revoked"
    }
