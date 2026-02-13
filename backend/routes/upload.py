from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import List
import tempfile
import os

from model.pydantic_models import URLRequest
from document_loaders.pdf_loader import process_pdf
from document_loaders.csv_loader import process_csv, process_csv_streaming
from document_loaders.web_loader import process_url
from services.vector_service import (
    create_vector_store, get_vector_store, set_vector_store,
    conversation_chains, session_chat_histories, chroma_client
)

router = APIRouter(tags=["Upload"])


@router.post("/upload_url")
async def upload_url(request: URLRequest):
    """Upload and process a web URL"""
    if not request.url:
        raise HTTPException(status_code=400, detail="No URL provided")
    
    try:
        vector_store = create_vector_store()
        set_vector_store(vector_store)
        
        # Process the URL
        chunks = process_url(request.url)
        
        # Add URL to metadata for all chunks
        for chunk in chunks:
            chunk.metadata["filename"] = request.url
        
        # Add chunks to vector store
        if chunks:
            vector_store.add_documents(chunks)
            
            # Clear existing conversation chains to force recreation with new documents
            conversation_chains.clear()
        
        return {
            "message": f"Successfully processed URL: {request.url}",
            "files": [{
                "filename": request.url,
                "chunks": len(chunks),
                "type": "url"
            }],
            "total_chunks": len(chunks)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """Upload and process PDF or CSV files with optimized batch processing"""
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    
    processed_files = []
    all_chunks = []
    
    try:
        vector_store = create_vector_store()
        set_vector_store(vector_store)
        
        for file in files:
            # Check file type
            if not (file.filename.endswith('.pdf') or file.filename.endswith('.csv')):
                raise HTTPException(
                    status_code=400, 
                    detail=f"Unsupported file type: {file.filename}. Only PDF and CSV files are supported."
                )
            
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
                content = await file.read()
                tmp_file.write(content)
                tmp_file_path = tmp_file.name
            
            try:
                # Process based on file type
                if file.filename.endswith('.pdf'):
                    chunks = process_pdf(tmp_file_path)
                elif file.filename.endswith('.csv'):
                    # Use streaming for very large CSVs (>50MB)
                    file_size_mb = len(content) / (1024 * 1024)
                    if file_size_mb > 50:
                        chunks = process_csv_streaming(tmp_file_path, chunk_size=500)
                    else:
                        chunks = process_csv(tmp_file_path, chunk_size=50)
                
                # Validate chunks before adding
                valid_chunks = []
                for chunk in chunks:
                    # Ensure chunk is a Document object with page_content
                    if hasattr(chunk, 'page_content') and isinstance(chunk.page_content, str):
                        # Ensure metadata exists and is a dict
                        if not hasattr(chunk, 'metadata'):
                            chunk.metadata = {}
                        if chunk.metadata is None:
                            chunk.metadata = {}
                        
                        # Add filename to metadata
                        chunk.metadata["filename"] = file.filename
                        valid_chunks.append(chunk)
                    else:
                        print(f"Warning: Invalid chunk detected, skipping: {type(chunk)}")
                
                if not valid_chunks:
                    print(f"Warning: No valid chunks generated from {file.filename}")
                    continue
                
                all_chunks.extend(valid_chunks)
                
                processed_files.append({
                    "filename": file.filename,
                    "chunks": len(valid_chunks),
                    "type": "PDF" if file.filename.endswith('.pdf') else "CSV",
                    "size_mb": round(len(content) / (1024 * 1024), 2)
                })
                
            except Exception as chunk_error:
                print(f"Error processing file {file.filename}: {str(chunk_error)}")
                import traceback
                traceback.print_exc()
                raise HTTPException(
                    status_code=500, 
                    detail=f"Error processing file {file.filename}: {str(chunk_error)}"
                )
            finally:
                # Clean up temporary file
                try:
                    os.unlink(tmp_file_path)
                except:
                    pass
        
        # Batch add all chunks to vector store for better performance
        if all_chunks:
            # Process in batches to avoid memory issues
            batch_size = 50
            for i in range(0, len(all_chunks), batch_size):
                batch = all_chunks[i:i + batch_size]
                try:
                    vector_store.add_documents(batch)
                except Exception as batch_error:
                    print(f"Error adding batch {i//batch_size} to vector store: {str(batch_error)}")
                    raise HTTPException(
                        status_code=500,
                        detail=f"Error adding documents to vector store: {str(batch_error)}"
                    )
            
            # Clear existing conversation chains to force recreation with new documents
            conversation_chains.clear()
        
        return {
            "message": f"Successfully processed {len(processed_files)} file(s)",
            "files": processed_files,
            "total_chunks": len(all_chunks)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Unexpected error in upload: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")


@router.delete("/reset")
async def reset_knowledge_base():
    """Reset the vector store and all chat history"""
    try:
        # Reset ChromaDB collection
        chroma_client.reset()
        
        # Reset global variables
        set_vector_store(None)
        conversation_chains.clear()
        session_chat_histories.clear()
        
        return {"message": "Knowledge base reset successful."}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
