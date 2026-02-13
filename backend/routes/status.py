from fastapi import APIRouter

from model.connect_db import get_db
from services.vector_service import get_vector_store, session_chat_histories

router = APIRouter(tags=["Status"])


@router.get("/")
async def root():
    """Health check endpoint"""
    db = get_db()
    return {"message": "DataMind Ai is running", "status": "healthy"}


@router.get("/status")
async def get_status():
    """Get current status of the DataMind Ai"""
    vector_store = get_vector_store()
    
    doc_count = 0
    if vector_store:
        try:
            collection = vector_store._collection
            doc_count = collection.count()
        except:
            doc_count = 0
    
    # Count total active sessions
    active_sessions = len(session_chat_histories)
    
    # Count sessions from database
    try:
        db = get_db()
        sessions_collection = db.chat_sessions
        total_sessions = sessions_collection.count_documents({})
    except:
        total_sessions = 0
    
    return {
        "has_documents": doc_count > 0,
        "document_count": doc_count,
        "active_sessions": active_sessions,
        "total_sessions": total_sessions,
        "chat_history_length": sum(len(history) for history in session_chat_histories.values())
    }
