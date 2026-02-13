from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
import jwt
import os

from model.connect_db import find_user
from model.response_schema import User

router = APIRouter(tags=["Authentication"])

SECRET_KEY = os.getenv("SECRET_KEY")


@router.post("/login")
async def login(user: User):
    """
    User login endpoint
    Returns JWT token containing user email and user_id for session management
    """
    # Encode credentials for database lookup
    encoded = jwt.encode({"email": user.email, "password": user.password}, SECRET_KEY, algorithm="HS256")
    existing_user = find_user(encoded)
    
    if existing_user and existing_user["password"] == user.password:
        # Extract user_id from MongoDB document
        user_id = str(existing_user.get("_id", ""))
        
        # Create JWT token with email and user_id
        token_payload = {
            "email": user.email,
            "user_id": user_id  # Include user_id for organization registration
        }
        encoded_token = jwt.encode(token_payload, SECRET_KEY, algorithm="HS256")
        
        return JSONResponse(
            content={"token": encoded_token}, 
            status_code=status.HTTP_200_OK
        )
    
    return JSONResponse(
        content={"message": "Invalid email or password."},
        status_code=status.HTTP_401_UNAUTHORIZED
    )
