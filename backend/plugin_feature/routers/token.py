#token Exchange Router for Plugin Feature handles server-to-server token exchange for project-scoped access

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
import logging

from ..auth import verify_credentials
from ..services.auth_service import mint_project_token, TOKEN_EXPIRE_MINUTES
from model.plugin_db import get_project, check_project_ownership

logger = logging.getLogger(__name__)

router = APIRouter()


class TokenRequest(BaseModel):
    """Request model for token exchange"""
    client_id: str
    client_secret: str
    project_id: str


class TokenResponse(BaseModel):
    """Response model for token exchange"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = TOKEN_EXPIRE_MINUTES * 60 


@router.post("/token", response_model=TokenResponse)
async def exchange_token(request: TokenRequest):
    """
    Exchange client credentials for a project-scoped JWT token.
    
    This is a server-to-server endpoint for enterprise applications
    to obtain temporary access tokens for the chat API.
    
    Args:
        request: Contains client_id, client_secret, and project_id
        
    Returns:
        JWT access_token with 60-minute expiration
        
    Raises:
        401: Invalid client credentials
        403: Project not found or access denied
        404: Project not found
    """
    logger.info(f"Token exchange request for project: {request.project_id[:8]}...")
    
    # Verify client credentials
    if not verify_credentials(request.client_id, request.client_secret):
        logger.warning(f"Token exchange failed: Invalid credentials for {request.client_id[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )
    
    # Verify project exists
    project = get_project(request.project_id)
    if not project:
        logger.warning(f"Token exchange failed: Project not found {request.project_id[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found"
        )
    
    # Verify project ownership
    if not check_project_ownership(request.project_id, request.client_id):
        logger.warning(f"Token exchange failed: Ownership mismatch for {request.project_id[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this project"
        )
    
    # Verify project is active
    if not project.get("is_active", False):
        logger.warning(f"Token exchange failed: Project revoked {request.project_id[:8]}...")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project has been revoked"
        )
    
    # Mint JWT token
    try:
        access_token = mint_project_token(request.project_id, request.client_id)
        logger.info(f"Token issued for project: {request.project_id[:8]}...")
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=TOKEN_EXPIRE_MINUTES * 60
        )
    except ValueError as e:
        logger.error(f"Token minting failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate token"
        )
