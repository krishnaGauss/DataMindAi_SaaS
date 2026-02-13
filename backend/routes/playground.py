from fastapi import APIRouter, File, UploadFile, HTTPException, Header, Form
from typing import List, Optional
from datetime import datetime, timezone
import jwt
import os
import tempfile
import uuid
import secrets

from langchain.prompts import PromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain

from model.connect_db import get_db
from model.pydantic_models import APIKey, PluginChatRequest
from document_loaders.pdf_loader import process_pdf
from document_loaders.csv_loader import process_csv
from document_loaders.web_loader import process_url
from services.vector_service import create_vector_store, get_llm

router = APIRouter(tags=["Playground"])

SECRET_KEY = os.getenv("SECRET_KEY")


@router.post("/playground/process")
async def playground_process(
    files: List[UploadFile] = File(None),
    url: Optional[str] = Form(None),
    authorization: Optional[str] = Header(None)
):
    """
    Process uploaded files or URL, create a dedicated vector collection,
    and return an API key for the plugin.
    """
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.split(" ")[1]
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_email = decoded["email"]
        db = get_db()
        user_info = db.users.find_one({"email": user_email})
        if not user_info:
            raise HTTPException(status_code=404, detail="User not found")
        user_id = str(user_info['_id'])
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

    if not files and not url:
        raise HTTPException(status_code=400, detail="No files or URL provided")

    # Generate API Key and Collection ID
    api_key_str = "sk-" + secrets.token_urlsafe(32)
    collection_id = f"col_{uuid.uuid4().hex}"
    
    # Create Vector Store for this collection
    try:
        local_vector_store = create_vector_store(collection_name=collection_id)
        
        all_chunks = []
        processed_info = []

        # Process URL if provided
        if url:
            try:
                chunks = process_url(url)
                for chunk in chunks:
                    chunk.metadata["filename"] = url
                all_chunks.extend(chunks)
                processed_info.append({"type": "url", "name": url, "chunks": len(chunks)})
            except Exception as e:
                print(f"Error processing URL {url}: {e}")

        # Process Files if provided
        if files:
            for file in files:
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
                    content = await file.read()
                    tmp_file.write(content)
                    tmp_file_path = tmp_file.name
                
                try:
                    chunks = []
                    if file.filename.endswith('.pdf'):
                        chunks = process_pdf(tmp_file_path)
                    elif file.filename.endswith('.csv'):
                        # Simplified CSV processing for playground
                        chunks = process_csv(tmp_file_path, chunk_size=50)
                    
                    valid_chunks = []
                    for chunk in chunks:
                        if hasattr(chunk, 'page_content') and isinstance(chunk.page_content, str):
                            if not hasattr(chunk, 'metadata') or chunk.metadata is None:
                                chunk.metadata = {}
                            chunk.metadata["filename"] = file.filename
                            valid_chunks.append(chunk)
                    
                    all_chunks.extend(valid_chunks)
                    processed_info.append({"type": "file", "name": file.filename, "chunks": len(valid_chunks)})

                except Exception as e:
                    print(f"Error processing file {file.filename}: {e}")
                finally:
                    try:
                        os.unlink(tmp_file_path)
                    except:
                        pass

        if not all_chunks:
             raise HTTPException(status_code=400, detail="No valid content could be processed from the inputs.")

        # Batch add to vector store
        batch_size = 50
        for i in range(0, len(all_chunks), batch_size):
            batch = all_chunks[i:i + batch_size]
            local_vector_store.add_documents(batch)

        # Save API Key to MongoDB
        api_key_doc = APIKey(
            key=api_key_str,
            user_id=user_id,
            name=f"Key for {len(processed_info)} items - {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            created_at=datetime.now(timezone.utc).isoformat(),
            collection_id=collection_id
        )
        
        db.api_keys.insert_one(api_key_doc.dict())

        return {
            "message": "Processing complete",
            "api_key": api_key_str,
            "details": processed_info,
            "collection_id": collection_id
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@router.post("/api/plugin/chat")
async def plugin_chat(request: PluginChatRequest):
    """
    Chat endpoint for the external plugin using the provided API key.
    """
    db = get_db()
    api_key_doc = db.api_keys.find_one({"key": request.api_key})
    
    if not api_key_doc:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    
    collection_id = api_key_doc.get("collection_id")
    if not collection_id:
        raise HTTPException(status_code=500, detail="API Key has no associated collection")

    try:
        # Create a temporary chain for this request
        vector_store = create_vector_store(collection_name=collection_id)
        llm = get_llm()
        
        # Check if documents exist
        try:
            # Quick check
            vector_store._collection.count()
        except:
             return {"response": "No documents found in this collection.", "source_documents": []}

        retrieval_prompt_template = """Given the following documents, answer the question.
Documents:
{context}

Question: {question}

Answer:"""
        
        enhanced_prompt = PromptTemplate(
            input_variables=["chat_history", "context", "question"],
            template=retrieval_prompt_template
        )
        
        memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer", 
            human_prefix="User",
            ai_prefix="Assistant"
        )
        
        chain = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=vector_store.as_retriever(search_kwargs={"k": 3}),
            memory=memory,
            return_source_documents=True,
            chain_type="stuff",
            combine_docs_chain_kwargs={
                "prompt": enhanced_prompt,
                "document_variable_name": "context"
            },
            get_chat_history=lambda h: "\n".join([f"User: {x[0]}\nAssistant: {x[1]}" for x in h])
        )

        result = chain({
            "question": request.message,
            "chat_history": request.history or []
        })

        source_docs = []
        if "source_documents" in result:
            for doc in result["source_documents"]:
                filename = doc.metadata.get("filename", "Unknown")
                source_docs.append(filename)

        return {
            "response": result["answer"],
            "source_documents": list(set(source_docs))
        }

    except Exception as e:
        print(f"Plugin chat error: {e}")
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@router.get("/api/keys")
async def get_my_api_keys(authorization: Optional[str] = Header(None)):
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    token = authorization.split(" ")[1]
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_email = decoded["email"]
        db = get_db()
        user_info = db.users.find_one({"email": user_email})
        if not user_info:
            raise HTTPException(status_code=404, detail="User not found")
        user_id = str(user_info['_id'])
        
        keys = list(db.api_keys.find({"user_id": user_id}))
        for k in keys:
            k['_id'] = str(k['_id'])
            
        return {"api_keys": keys}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
