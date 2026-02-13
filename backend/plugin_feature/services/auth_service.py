#Authorization Service for Plugin Feature handles jwt verification and minting
import os
import jwt
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from model.plugin_db import get_project

logger = logging.getLogger(__name__)

security = HTTPBearer()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60  


def mint_project_token(project_id: str, client_id: str) -> str:
    if not SECRET_KEY:
        logger.error("SECRET_KEY not configured in environment")
        raise ValueError("SECRET_KEY not configured")
    
    expire = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    
    payload = {
        "project_id": project_id,
        "client_id": client_id,
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "plugin_access"
    }
    
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    logger.info(f"Minted token for project: {project_id[:8]}...")
    
    return token


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("Token has expired")
        return None
    except jwt.InvalidTokenError as e:
        logger.warning(f"Invalid token: {e}")
        return None


async def verify_plugin_token(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    token = credentials.credentials
    
    # Decode and validate token
    payload = decode_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Verify token type
    if payload.get("type") != "plugin_access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    project_id = payload.get("project_id")
    client_id = payload.get("client_id")
    
    if not project_id or not client_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Verify project is still active in MongoDB
    project = get_project(project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project not found"
        )
    
    if not project.get("is_active", False):
        logger.warning(f"Access denied: Project {project_id[:8]}... is revoked")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project has been revoked"
        )
    
    # Verify ownership matches
    if project.get("client_id") != client_id:
        logger.warning(f"Token client_id mismatch for project {project_id[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    logger.info(f"Token verified for project: {project_id[:8]}...")
    
    return {
        "project_id": project_id,
        "client_id": client_id,
        "project_name": project.get("name", "Unknown")
    }
