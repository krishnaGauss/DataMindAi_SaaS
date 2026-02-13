#authentication service for plugin, handles enterprise registration and credential management
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
import bcrypt
import uuid
import secrets
import string
from datetime import datetime

from .models.enterprise import (
    EnterpriseCreate,
    EnterpriseResponse,
    SecretRegenerateRequest,
    UserSecretRegenerateRequest,
    SecretRegenerateResponse,
    Enterprise
)
from model.plugin_db import (
    get_enterprise,
    get_enterprise_by_email,
    create_enterprise,
    update_enterprise_secret,
    get_enterprise_by_user
)

router = APIRouter()


def generate_client_id() -> str:
    """Generate a unique client ID"""
    return f"client_{uuid.uuid4().hex}"


def generate_client_secret(length: int = 32) -> str:
    """Generate a secure random client secret"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def hash_secret(secret: str) -> str:
    """Hash a client secret using bcrypt"""
    return bcrypt.hashpw(secret.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_secret(plain_secret: str, hashed_secret: str) -> bool:
    """Verify a plain secret against a hashed secret"""
    try:
        return bcrypt.checkpw(plain_secret.encode('utf-8'), hashed_secret.encode('utf-8'))
    except Exception as e:
        print(f"Error verifying secret: {e}")
        return False


def verify_credentials(client_id: str, client_secret: str) -> bool:
    """
    Verify client credentials against database
    Returns True if credentials are valid, False otherwise
    """
    enterprise = get_enterprise(client_id)
    if not enterprise:
        return False
    
    if not enterprise.get('is_active', False):
        return False
    
    return verify_secret(client_secret, enterprise['hashed_client_secret'])


@router.post("/org_register", response_model=EnterpriseResponse, status_code=status.HTTP_201_CREATED)
async def register_organization(request: EnterpriseCreate):
    """
    Register a new organization/enterprise
    Returns client_id and client_secret (one-time view)
    """
    # Check if email already exists
    existing = get_enterprise_by_email(request.email)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An organization with this email already exists"
        )
    
    # Generate credentials
    client_id = generate_client_id()
    client_secret = generate_client_secret()
    hashed_secret = hash_secret(client_secret)
    
    # Create enterprise document
    enterprise_data = {
        "organization_name": request.organization_name,
        "email": request.email,
        "user_id": request.user_id,
        "client_id": client_id,
        "hashed_client_secret": hashed_secret,
        "created_at": datetime.utcnow(),
        "is_active": True
    }
    
    # Save to database
    success = create_enterprise(enterprise_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create organization"
        )
    
    # Return credentials (only time the plain secret is shown)
    return EnterpriseResponse(
        client_id=client_id,
        client_secret=client_secret,
        organization_name=request.organization_name,
        email=request.email,
        user_id=request.user_id
    )


class UserStatusRequest(BaseModel):
    """Request model for checking user registration status"""
    user_id: str


@router.post("/status")
async def check_registration_status(request: UserStatusRequest):
    """
    Check if a user has an existing enterprise registration
    Uses POST with JSON body for security (avoids exposing user_id in URL)
    """
    enterprise = get_enterprise_by_user(request.user_id)
    if not enterprise:
        return {"registered": False}
    
    return {
        "registered": True,
        "client_id": enterprise["client_id"],
        "organization_name": enterprise["organization_name"],
        "is_active": enterprise.get("is_active", True)
    }


@router.post("/regenerate_secret", response_model=SecretRegenerateResponse)
async def regenerate_secret(request: SecretRegenerateRequest):
    """
    Regenerate client secret for an enterprise
    Requires current credentials for verification
    Returns new client_secret (one-time view)
    """
    # Verify current credentials
    if not verify_credentials(request.client_id, request.client_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )
    
    # Generate new secret
    new_secret = generate_client_secret()
    new_hashed_secret = hash_secret(new_secret)
    
    # Update in database
    success = update_enterprise_secret(request.client_id, new_hashed_secret)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to regenerate secret"
        )
    
    return SecretRegenerateResponse(
        client_id=request.client_id,
        client_secret=new_secret
    )


@router.post("/regenerate_secret_by_user", response_model=SecretRegenerateResponse)
async def regenerate_secret_by_user(request: UserSecretRegenerateRequest):
    """
    Regenerate secret using User ID (Recovery flow)
    """
    enterprise = get_enterprise_by_user(request.user_id)
    if not enterprise:
        raise HTTPException(status_code=404, detail="Enterprise not found")
    
    # Generate new secret
    new_secret = generate_client_secret()
    new_hashed_secret = hash_secret(new_secret)
    
    # Update in database
    success = update_enterprise_secret(enterprise["client_id"], new_hashed_secret)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to regenerate secret")
    
    return SecretRegenerateResponse(
        client_id=enterprise["client_id"],
        client_secret=new_secret
    )
