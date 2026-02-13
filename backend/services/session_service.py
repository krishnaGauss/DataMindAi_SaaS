#Session management service module.
#Handles chat session creation, storage, and retrieval.
from datetime import datetime, timezone
from typing import Dict

from model.connect_db import get_db
from model.pydantic_models import Message, ChatSession, TableData
from utils.database_helpers import serialize_document
from reasoners.table_reasoner import parse_markdown_table


def generate_session_title(content: str, max_length: int = 50) -> str:
    """Generate a session title from the first user message"""
    if not content or not content.strip():
        return "New Chat"
    
    # Clean the content
    cleaned_content = content.strip()
    
    # If content is short enough, use it as is
    if len(cleaned_content) <= max_length:
        return cleaned_content
    
    # If content is too long, truncate and add ellipsis
    # Try to break at word boundary
    words = cleaned_content.split()
    title = ""
    
    for word in words:
        if len(title + " " + word) <= max_length - 3:  # -3 for "..."
            title += (" " + word) if title else word
        else:
            break
    
    if title:
        return title + "..."
    else:
        # If even the first word is too long, just truncate
        return cleaned_content[:max_length-3] + "..."


def update_session_title_from_first_message(session: ChatSession) -> ChatSession:
    """Update session title based on the first user message"""
    # Find the first user message
    for message in session.messages:
        if message.type == 'user' and message.content.strip():
            new_title = generate_session_title(message.content)
            session.title = new_title
            break
    
    return session


def create_new_session(user_info: dict) -> ChatSession:
    """Create a new chat session"""
    session_id = f"session-{int(datetime.now().timestamp() * 1000)}"
    current_time = datetime.now(timezone.utc).isoformat()
    
    return ChatSession(
        id=session_id,
        title="New Chat",
        messages=[],
        user_id=str(user_info['_id']),
        createdAt=current_time,
        lastActivity=current_time
    )


def save_session_to_db(session: ChatSession) -> bool:
    """Save chat session to MongoDB with title updated from first user message"""
    try:
        db = get_db()
        sessions_collection = db.chat_sessions
        
        for message in session.messages:
            if message.type == 'bot' and not message.table_data:
                parsed_data = parse_markdown_table(message.content)
                
                if parsed_data and parsed_data.get("headers"):
                    message.is_table = True
                    message.table_data = TableData(**parsed_data)
        
        updated_session = update_session_title_from_first_message(session)
        
        session_dict = updated_session.dict()
        session_dict['_id'] = updated_session.id
        
        # upsert session
        sessions_collection.replace_one(
            {"_id": updated_session.id},
            session_dict,
            upsert=True
        )
        return True
    except Exception as e:
        print(f"Error saving session to DB: {e}")
        return False


def load_sessions_from_db(user_info: dict) -> Dict[str, ChatSession]:
    """Load all chat sessions for a specific user from MongoDB"""
    try:
        if not user_info or '_id' not in user_info:
            print("Invalid user_info provided to load_sessions_from_db")
            return {}
            
        db = get_db()
        userId = str(user_info['_id'])  
        sessions_collection = db.chat_sessions

        sessions = {}
        for doc in sessions_collection.find({"user_id": userId}):
            try:
                doc_serialized = serialize_document(doc)

                # Validate required fields
                if 'id' not in doc_serialized or not doc_serialized['id']:
                    print(f"Skipping session with missing or invalid id: {doc_serialized}")
                    continue

                session_id = doc_serialized['id']  
                messages = [
                    Message(**msg_data) for msg_data in doc_serialized.get('messages', [])
                ]

                chat_session = ChatSession(
                    id=session_id,
                    title=doc_serialized.get('title', 'Untitled Session'),
                    messages=messages,
                    user_id=doc_serialized['user_id'],
                    createdAt=doc_serialized.get('createdAt', datetime.now(timezone.utc).isoformat()),
                    lastActivity=doc_serialized.get('lastActivity', datetime.now(timezone.utc).isoformat())
                )

                sessions[session_id] = chat_session
            except Exception as session_error:
                print(f"Error processing individual session: {session_error}")
                continue

        return sessions
    except Exception as e:
        print(f"Error loading sessions from DB: {e}")
        return {}


def delete_session_from_db(session_id: str) -> bool:
    """Delete a chat session from MongoDB"""
    try:
        db = get_db()
        sessions_collection = db.chat_sessions
        
        result = sessions_collection.delete_one({"_id": session_id})
        return result.deleted_count > 0
    except Exception as e:
        print(f"Error deleting session from DB: {e}")
        return False
