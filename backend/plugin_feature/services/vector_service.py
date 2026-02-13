
import os
import logging
from typing import List, Dict, Any
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.schema import Document
import chromadb
from chromadb.config import Settings
from fastapi import UploadFile
import tempfile
import asyncio

from document_loaders.pdf_loader import process_pdf
from document_loaders.csv_loader import process_csv
from document_loaders.web_loader import process_url

logger = logging.getLogger(__name__)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PLUGIN_COLLECTION_NAME = "plugin_vectors"

chroma_client = chromadb.PersistentClient(
    path="./chroma_db",
    settings=Settings(
        anonymized_telemetry=False,
        allow_reset=True
    )
)

embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)


class VectorService:
    def __init__(self):
        self.vector_store = Chroma(
            client=chroma_client,
            collection_name=PLUGIN_COLLECTION_NAME,
            embedding_function=embeddings
        )
        logger.info(f"VectorService initialized with collection: {PLUGIN_COLLECTION_NAME}")

    def _add_project_metadata(self, documents: List[Document], project_id: str):
        for doc in documents:
            if not doc.metadata:
                doc.metadata = {}
            doc.metadata["project_id"] = project_id

    async def ingest_files(self, project_id: str, files: List[UploadFile]) -> Dict[str, Any]:
        logger.info(f"Starting file ingestion for project: {project_id}, files: {[f.filename for f in files]}")
        processed_stats = []
        all_chunks = []

        for file in files:
            # Save temporary file
            suffix = os.path.splitext(file.filename)[1].lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                content = await file.read()
                tmp_file.write(content)
                tmp_path = tmp_file.name

            try:
                logger.info(f" Processing file: {file.filename} (type: {suffix})")
                chunks = []
                if suffix == ".pdf":
                    chunks = process_pdf(tmp_path)
                elif suffix == ".csv":
                    chunks = process_csv(tmp_path)
                
                if chunks:
                    self._add_project_metadata(chunks, project_id)
                    
                   
                    for chunk in chunks:
                        chunk.metadata["filename"] = file.filename
                    
                    all_chunks.extend(chunks)
                    processed_stats.append(file.filename)
                    logger.info(f" Processed {file.filename}: {len(chunks)} chunks extracted")
                else:
                    logger.warning(f" No content extracted from {file.filename}")

            except Exception as e:
                error_msg = f"{file.filename} (Failed: {str(e)})"
                logger.error(f" Error processing {file.filename}: {str(e)}", exc_info=True)
                processed_stats.append(error_msg)

            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)

        # Batch insert into ChromaDB
        if all_chunks:
            logger.info(f" Adding {len(all_chunks)} chunks to ChromaDB in batches...")
            # Batch size to prevent OOM
            BATCH_SIZE = 100
            total_chunks = len(all_chunks)
            for i in range(0, total_chunks, BATCH_SIZE):
                batch = all_chunks[i : i + BATCH_SIZE]
                self.vector_store.add_documents(batch)
                logger.info(f" Batch {i//BATCH_SIZE + 1}: Added {len(batch)} chunks to vector DB")
            logger.info(f" Successfully indexed all {total_chunks} chunks for project: {project_id}")
        else:
            logger.warning(f" No chunks to index for project: {project_id}")
        
        return {
            "processed_files": processed_stats,
            "total_chunks_added": len(all_chunks)
        }

    async def ingest_urls(self, project_id: str, urls: List[str]) -> Dict[str, Any]:
        """
        Process URLs and store vectors with project isolation.
        """
        logger.info(f" Starting URL ingestion for project: {project_id}, URLs: {urls}")
        processed_stats = []
        all_chunks = []

        for url in urls:
            try:
                logger.info(f" Processing URL: {url}")
                # Run process_url in a thread executor if it is blocking
                # process_url uses requests (sync), so we should separate it.
                chunks = await asyncio.to_thread(process_url, url)
                
                if chunks:
                    self._add_project_metadata(chunks, project_id)
                    all_chunks.extend(chunks)
                    processed_stats.append(url)
                    logger.info(f"Processed {url}: {len(chunks)} chunks extracted")
                else:
                    logger.warning(f" No content extracted from {url}")
            
            except Exception as e:
                error_msg = f"{url} (Failed: {str(e)})"
                logger.error(f" Error processing {url}: {str(e)}", exc_info=True)
                processed_stats.append(error_msg)

        # Batch insert
        if all_chunks:
            logger.info(f" Adding {len(all_chunks)} chunks from URLs to ChromaDB in batches...")
            BATCH_SIZE = 100
            for i in range(0, len(all_chunks), BATCH_SIZE):
                batch = all_chunks[i : i + BATCH_SIZE]
                self.vector_store.add_documents(batch)
                logger.info(f" Batch {i//BATCH_SIZE + 1}: Added {len(batch)} chunks to vector DB")
            logger.info(f" Successfully indexed all {len(all_chunks)} chunks from URLs for project: {project_id}")
        else:
            logger.warning(f" No chunks to index from URLs for project: {project_id}")

        return {
            "processed_urls": processed_stats,
            "total_chunks_added": len(all_chunks)
        }
