from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    source_documents: List[str] = []
    session_id: str
    is_table: bool = False
    table_data: Optional[dict] = None
    
class User(BaseModel):
    email: str
    password: str