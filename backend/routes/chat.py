from fastapi import APIRouter, HTTPException
import uuid

from model.response_schema import ChatRequest, ChatResponse
from services.vector_service import (
    get_vector_store, get_conversation_chain, 
    session_chat_histories
)
from reasoners.table_reasoner import detect_table_request, generate_table_response

router = APIRouter(tags=["Chat"])


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with the RAG model"""
    session_id = request.session_id or str(uuid.uuid4())
    
    # Get or create conversation chain for this session
    chain = get_conversation_chain(session_id)
    
    if chain is None:
        return ChatResponse(
            response="I don't have any documents to reference yet. Please upload some PDF or CSV files first, and I'll be happy to answer questions about their content.",
            source_documents=[],
            session_id=session_id
        )
    
    try:
        vector_store = get_vector_store()
        is_table_request = detect_table_request(request.message)
        
        if is_table_request:
            # Generate table response
            result = await generate_table_response(request.message, vector_store, session_id)
            
            if session_id not in session_chat_histories:
                session_chat_histories[session_id] = []
            
            session_history = session_chat_histories[session_id]
            session_history.append((request.message, result["response"]))
            
            if len(session_history) > 10:
                session_history = session_history[-10:]
            
            session_chat_histories[session_id] = session_history
            
            return ChatResponse(
                response=result["response"],
                source_documents=result["source_documents"],
                session_id=session_id,
                is_table=result["is_table"],
                table_data=result.get("table_data")
            )
        else:
            # Get session-specific chat history
            session_history = session_chat_histories.get(session_id, [])

            # Enhanced retrieval
            retriever = chain.retriever
            relevant_docs = retriever.get_relevant_documents(request.message)

            # Get response from conversation chain
            result = chain({
                "question": request.message,
                "chat_history": session_history
            })

            # Extract source documents
            source_docs = []
            if "source_documents" in result:
                for doc in result["source_documents"]:
                    filename = doc.metadata.get("filename", "Unknown")
                    page = doc.metadata.get("page", "")
                    row_info = ""
                    
                    if "row_start" in doc.metadata and "row_end" in doc.metadata:
                        row_start = doc.metadata['row_start']
                        row_end = doc.metadata['row_end']
                        row_info = f" (rows {row_start}-{row_end})"
                    
                    page_info = f" (page {page + 1})" if page != "" else ""
                    source_docs.append(f"{filename}{row_info}{page_info}")

            # Update session-specific chat history
            session_history.append((request.message, result["answer"]))

            # Keep chat history manageable (last 25 exchanges)
            if len(session_history) > 25:
                session_history = session_history[-25:]

            session_chat_histories[session_id] = session_history

            return ChatResponse(
                response=result["answer"],
                source_documents=list(set(source_docs)),  # Remove duplicates
                session_id=session_id
            )
        
    except Exception as e:
        return ChatResponse(
            response="I apologize, but I couldn't find relevant information in the uploaded documents to answer your question. Please make sure your question relates to the content of the uploaded files.",
            source_documents=[],
            session_id=session_id
        )
