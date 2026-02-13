from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from datetime import datetime, timezone
import jwt
import os

from model.connect_db import get_db
from model.pydantic_models import (
    Message, ChatSession, ChatSessionRequest, 
    ChatSessionResponse, ChatHistoryResponse, TokenRequest, TableData
)
from utils.database_helpers import serialize_document
from services.session_service import (
    create_new_session, save_session_to_db, 
    load_sessions_from_db, delete_session_from_db
)
from services.vector_service import conversation_chains, session_chat_histories

router = APIRouter(tags=["Sessions"])

SECRET_KEY = os.getenv("SECRET_KEY")


def get_snippet(content: str, query: str, max_length: int = 150) -> str:
    """Extract a snippet around the search query"""
    query_lower = query.lower()
    content_lower = content.lower()
    
    index = content_lower.find(query_lower)
    if index == -1:
        return content[:max_length] + "..." if len(content) > max_length else content
    
    start = max(0, index - 50)
    end = min(len(content), index + len(query) + 50)
    
    snippet = content[start:end]
    if start > 0:
        snippet = "..." + snippet
    if end < len(content):
        snippet = snippet + "..."
    
    return snippet


@router.get("/chat-history", response_model=ChatHistoryResponse)
async def get_chat_history(authorization: Optional[str] = Header(None)):
    """Get all chat sessions from database"""
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.split(" ")[1]
    
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        db = get_db()
        user_info = db.users.find_one({"email": decoded["email"]})
        
        if not user_info:
            raise HTTPException(status_code=404, detail="User not found")
        
        sessions = load_sessions_from_db(user_info)
        
        # If user has no sessions, automatically create one
        if not sessions or len(sessions) == 0:
            new_session = create_new_session(user_info)
            save_session_to_db(new_session)
            sessions = {new_session.id: new_session}
        
        return ChatHistoryResponse(sessions=sessions)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load chat history: {str(e)}")


@router.post("/chat-session", response_model=ChatSessionResponse)
async def save_chat_session(request: ChatSessionRequest):
    """Save or update a chat session"""
    try:
        success = save_session_to_db(request.session)
        if success:
            return ChatSessionResponse(
                success=True,
                message="Session saved successfully",
                session_id=request.session.id
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to save session")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving session: {str(e)}")


@router.delete("/chat-session/{session_id}")
async def delete_chat_session(session_id: str):
    """Delete a specific chat session"""
    try:
        success = delete_session_from_db(session_id)
        if success:
            # Clean up in-memory data for this session
            if session_id in conversation_chains:
                del conversation_chains[session_id]
            if session_id in session_chat_histories:
                del session_chat_histories[session_id]
            
            return {"message": f"Session {session_id} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Session not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting session: {str(e)}")


@router.post("/new-session")
async def create_chat_session(request: TokenRequest):
    """Create a new chat session"""
    try:
        decoded = jwt.decode(request.token, SECRET_KEY, algorithms="HS256")
        db = get_db()
        user_info = db.users.find_one({"email": decoded["email"]})
        new_session = create_new_session(user_info)
        success = save_session_to_db(new_session)
        
        if success:
            return {
                "session": new_session.dict(),
                "message": "New session created successfully"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to create session")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating session: {str(e)}")


@router.get("/session/{session_id}")
async def get_session(session_id: str):
    """Get a specific chat session"""
    try:
        db = get_db()
        sessions_collection = db.chat_sessions
        
        session_doc = sessions_collection.find_one({"_id": session_id})
        if not session_doc:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_serialized = serialize_document(session_doc)
        session_serialized['id'] = session_serialized['_id']
        del session_serialized['_id']
        
        return {"session": session_serialized}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving session: {str(e)}")


@router.get("/sessions/search")
async def search_sessions(query: str):
    """Search across all sessions for specific content"""
    try:
        if not query.strip():
            return {"results": []}
        
        db = get_db()
        sessions_collection = db.chat_sessions
        
        # Search in session titles and message content
        search_results = []
        
        # MongoDB text search (you may need to create text indexes)
        sessions = sessions_collection.find({
            "$or": [
                {"title": {"$regex": query, "$options": "i"}},
                {"messages.content": {"$regex": query, "$options": "i"}}
            ]
        })
        
        for session_doc in sessions:
            session_serialized = serialize_document(session_doc)
            session_id = session_serialized['_id']
            
            # Find matching messages
            matching_messages = []
            for i, message in enumerate(session_serialized.get('messages', [])):
                if query.lower() in message.get('content', '').lower():
                    matching_messages.append({
                        "message_index": i,
                        "message": message,
                        "snippet": get_snippet(message.get('content', ''), query)
                    })
            
            if matching_messages or query.lower() in session_serialized.get('title', '').lower():
                search_results.append({
                    "session_id": session_id,
                    "session_title": session_serialized.get('title', 'Untitled'),
                    "matching_messages": matching_messages
                })
        
        return {"results": search_results}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")
