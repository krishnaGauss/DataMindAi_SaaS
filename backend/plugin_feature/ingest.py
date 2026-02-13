#handles ingestion for plugin
from fastapi import APIRouter, HTTPException, Header, status, UploadFile, File
from typing import List
from pydantic import BaseModel
import logging

from .auth import verify_credentials
from .services.vector_service import VectorService
from model.plugin_db import (
    get_project,
    check_project_ownership,
    add_project_source_files,
    add_project_source_urls
)

logger = logging.getLogger(__name__)

router = APIRouter()
vector_service = VectorService()


class IngestUrlsRequest(BaseModel):
    urls: List[str]


@router.post("/projects/{project_id}/ingest-files")
async def ingest_files(
    project_id: str,
    files: List[UploadFile] = File(...),
    x_client_id: str = Header(..., alias="X-Client-ID"),
    x_client_secret: str = Header(..., alias="X-Client-Secret")
):
    """
    Ingest multiple PDF or CSV files for a project
    """
    logger.info(f" File ingestion started for project_id: {project_id}, files count: {len(files)}")
    
    # Verify credentials
    if not verify_credentials(x_client_id, x_client_secret):
        logger.warning(f" Authentication failed for project_id: {project_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )
    
    # Check ownership
    if not check_project_ownership(project_id, x_client_id):
        logger.warning(f"Ownership check failed for project_id: {project_id}, client_id: {x_client_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project not found or access denied"
        )

    try:
        # Process files
        logger.info(f"Processing {len(files)} files for project_id: {project_id}")
        result = await vector_service.ingest_files(project_id, files)
        
        # Update project source tracking
        if result["processed_files"]:
            add_project_source_files(project_id, result["processed_files"])
            logger.info(f" Successfully indexed {len(result['processed_files'])} files for project_id: {project_id}")
            logger.info(f" Indexed files: {', '.join(result['processed_files'])}")
        else:
            logger.warning(f"No files were processed for project_id: {project_id}")

        return {
            "message": f"Processed {len(result['processed_files'])} files",
            "details": result
        }
    except Exception as e:
        logger.error(f"File ingestion failed for project_id: {project_id}, error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest files: {str(e)}"
        )


@router.post("/projects/{project_id}/ingest-urls")
async def ingest_urls(
    project_id: str,
    request: IngestUrlsRequest,
    x_client_id: str = Header(..., alias="X-Client-ID"),
    x_client_secret: str = Header(..., alias="X-Client-Secret")
):
    """
    Ingest multiple URLs for a project
    """
    logger.info(f" URL ingestion started for project_id: {project_id}, URLs count: {len(request.urls)}")
    
    # Verify credentials
    if not verify_credentials(x_client_id, x_client_secret):
        logger.warning(f" Authentication failed for project_id: {project_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client credentials"
        )

    # Check ownership
    if not check_project_ownership(project_id, x_client_id):
        logger.warning(f" Ownership check failed for project_id: {project_id}, client_id: {x_client_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Project not found or access denied"
        )
    
    try:
        # Process URLs
        logger.info(f"Processing {len(request.urls)} URLs for project_id: {project_id}")
        result = await vector_service.ingest_urls(project_id, request.urls)
        
        # Update project source tracking
        if result["processed_urls"]:
            add_project_source_urls(project_id, result["processed_urls"])
            logger.info(f" Successfully indexed {len(result['processed_urls'])} URLs for project_id: {project_id}")
            logger.info(f" Indexed URLs: {', '.join(result['processed_urls'])}")
        else:
            logger.warning(f" No URLs were processed for project_id: {project_id}")

        return {
            "message": f"Processed {len(result['processed_urls'])} URLs",
            "details": result
        }
    except Exception as e:
        logger.error(f" URL ingestion failed for project_id: {project_id}, error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to ingest URLs: {str(e)}"
        )
