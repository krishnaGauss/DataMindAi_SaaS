from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class TableData(BaseModel):
    headers: List[str]
    rows : List[List[str]]
    explanation: Optional[str] = ""
    notes: Optional[str] = ""


class Message(BaseModel):
    id: str
    type: str  # 'user', 'bot', 'system'
    content: str
    timestamp: str
    sources: Optional[List[str]] = []
    isError: Optional[bool] = False

    #---Updated table inferences---
    is_table: bool=False
    table_data: Optional[TableData] = None

class ChatSession(BaseModel):
    id: str
    title: str
    messages: List[Message]
    user_id: str
    createdAt: str
    lastActivity: str

class ChatSessionRequest(BaseModel):
    session: ChatSession

class ChatSessionResponse(BaseModel):
    success: bool
    message: str
    session_id: Optional[str] = None

class ChatHistoryResponse(BaseModel):
    sessions: Dict[str, ChatSession]
    
class TokenRequest(BaseModel):
    token: str

class URLRequest(BaseModel):
    url: str

class APIKey(BaseModel):
    key: str
    user_id: str
    name: str
    created_at: str
    collection_id: str

class APIKeyRequest(BaseModel):
    name: str
    token: str

class PluginChatRequest(BaseModel):
    message: str
    api_key: str
    history: Optional[List[tuple]] = []