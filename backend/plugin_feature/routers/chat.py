#Chat Router for Plugin Feature
#Handles JWT-protected chat endpoint with RAG functionality

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging

from ..services.auth_service import verify_plugin_token
from ..services.llm_service import get_llm_service

# logger config
logger = logging.getLogger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str


class SourceInfo(BaseModel):
    """Source document information"""
    filename: str
    preview: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str
    sources: Optional[List[Dict[str, str]]] = None


@router.post("/chat", response_model=ChatResponse)
async def plugin_chat(
    request: ChatRequest,
    token_data: Dict[str, Any] = Depends(verify_plugin_token)
):
    """
    Process a chat message using RAG with project-scoped context.
    
    Protected by JWT authentication. The project_id is extracted from
    the token and used to filter ChromaDB queries.
    
    Args:
        request: Contains the user's message
        token_data: Decoded JWT payload with project_id and client_id
        
    Returns:
        LLM response with optional source references
        
    Security:
        - JWT required in Authorization header
        - ChromaDB queries filtered by project_id (mandatory)
        - Generic error messages only (no internal details)
    """
    project_id = token_data.get("project_id")
    project_name = token_data.get("project_name", "Unknown")
    
    logger.info(f"💬 Chat request for project '{project_name}' ({project_id[:8]}...)")
    
    if not request.message or not request.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty"
        )
    
    try:
        llm_service = get_llm_service()
        result = await llm_service.query_with_context(
            project_id=project_id,
            message=request.message.strip(),
            include_sources=True
        )
        
        logger.info(f"Chat response generated for project {project_id[:8]}...")
        
        return ChatResponse(
            response=result.get("response", "Unable to process request."),
            sources=result.get("sources", [])
        )
        
    except Exception as e:
        # Log the actual error
        logger.error(f"Chat processing failed for project {project_id[:8]}...: {e}")
        
        return ChatResponse(
            response="Unable to process your request at this time. Please try again later.",
            sources=[]
        )
