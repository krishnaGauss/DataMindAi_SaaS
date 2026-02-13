"""
Database operations for Plugin Feature
Handles CRUD operations for enterprises and projects
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from .connect_db import get_db


#enterprise operations

def get_enterprise(client_id: str) -> Optional[Dict[str, Any]]:
    #Fetch enterprise by client_id
    db = get_db()
    return db.enterprises.find_one({"client_id": client_id})


def get_enterprise_by_email(email: str) -> Optional[Dict[str, Any]]:
    #Fetch enterprise by email
    db = get_db()
    return db.enterprises.find_one({"email": email})


def get_enterprise_by_user(user_id: str) -> Optional[Dict[str, Any]]:
    #Fetch enterprise by user_id
    db = get_db()
    return db.enterprises.find_one({"user_id": user_id})


def create_enterprise(enterprise_data: Dict[str, Any]) -> bool:
    #Insert new enterprise into database
    try:
        db = get_db()
        db.enterprises.insert_one(enterprise_data)
        return True
    except Exception as e:
        print(f"Error creating enterprise: {e}")
        return False


def update_enterprise_secret(client_id: str, new_hashed_secret: str) -> bool:
    #Update enterprise client secret
    try:
        db = get_db()
        result = db.enterprises.update_one(
            {"client_id": client_id},
            {"$set": {"hashed_client_secret": new_hashed_secret}}
        )
        return result.modified_count > 0
    except Exception as e:
        print(f"Error updating enterprise secret: {e}")
        return False


#project operations

def get_projects(client_id: str) -> List[Dict[str, Any]]:
    """Fetch all projects for a specific client"""
    db = get_db()
    projects = list(db.projects.find({"client_id": client_id}))
    return projects


def get_projects_by_user(user_id: str) -> List[Dict[str, Any]]:
    """Fetch all projects associated with a user's enterprise"""
    enterprise = get_enterprise_by_user(user_id)
    if not enterprise:
        return []
    
    return get_projects(enterprise["client_id"])


def get_project(project_id: str) -> Optional[Dict[str, Any]]:
    """Fetch a specific project by project_id"""
    db = get_db()
    return db.projects.find_one({"project_id": project_id})


def create_project(project_data: Dict[str, Any]) -> bool:
    """Insert new project into database"""
    try:
        db = get_db()
        db.projects.insert_one(project_data)
        return True
    except Exception as e:
        print(f"Error creating project: {e}")
        return False


def update_project_status(project_id: str, is_active: bool) -> bool:
    """Update project active status"""
    try:
        db = get_db()
        result = db.projects.update_one(
            {"project_id": project_id},
            {"$set": {"is_active": is_active}}
        )
        return result.modified_count > 0
    except Exception as e:
        print(f"Error updating project status: {e}")
        return False


def check_project_ownership(project_id: str, client_id: str) -> bool:
    """Verify that a project belongs to a specific client"""
    db = get_db()
    project = db.projects.find_one({"project_id": project_id, "client_id": client_id})
    return project is not None


def add_project_source_files(project_id: str, new_files: List[str]) -> bool:
    """Add files to project source_files list"""
    try:
        db = get_db()
        db.projects.update_one(
            {"project_id": project_id},
            {"$addToSet": {"source_files": {"$each": new_files}}}
        )
        return True
    except Exception as e:
        print(f"Error adding source files: {e}")
        return False


def add_project_source_urls(project_id: str, new_urls: List[str]) -> bool:
    """Add URLs to project source_urls list"""
    try:
        db = get_db()
        db.projects.update_one(
            {"project_id": project_id},
            {"$addToSet": {"source_urls": {"$each": new_urls}}}
        )
        return True
    except Exception as e:
        print(f"Error adding source urls: {e}")
        return False
