from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

#enterprise schema

class EnterpriseCreate(BaseModel):
    """Request model for creating a new enterprise"""
    organization_name: str = Field(..., min_length=1, max_length=200)
    email: EmailStr
    user_id: str


class EnterpriseResponse(BaseModel):
    """Response model for enterprise registration"""
    client_id: str
    client_secret: str  # Only shown once
    organization_name: str
    email: str
    user_id: Optional[str] = None
    message: str = "Store these credentials safely. The secret will not be shown again."


class Enterprise(BaseModel):
    """Database model for enterprise"""
    organization_name: str
    email: str
    user_id: str 
    client_id: str
    hashed_client_secret: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True


class SecretRegenerateRequest(BaseModel):
    """Request model for regenerating client secret"""
    client_id: str
    client_secret: str  


class UserSecretRegenerateRequest(BaseModel):
    """Request model for regenerating secret via user ID (lost secret recovery)"""
    user_id: str


class SecretRegenerateResponse(BaseModel):
    """Response model for secret regeneration"""
    client_id: str
    client_secret: str 
    message: str = "New secret generated. Store it safely. The old secret is now invalid."
