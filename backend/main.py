from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import os
import logging

# Plugin feature imports
from plugin_feature.auth import router as plugin_auth_router
from plugin_feature.projects import router as projects_router
from plugin_feature.ingest import router as ingest_router
from plugin_feature.routers.token import router as token_router
from plugin_feature.routers.chat import router as plugin_chat_router

# Route imports
from routes import (
    auth_router,
    chat_router,
    sessions_router,
    upload_router,
    playground_router,
    status_router
)

from dotenv import load_dotenv

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s:     %(name)s - %(message)s',
    handlers=[
        logging.StreamHandler()  
    ]
)

logger = logging.getLogger(__name__)
logger.info("Starting DataMind AI Backend...")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise ValueError("Please set OPENAI_API_KEY environment variable")

app = FastAPI(title="DataMind Ai", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    # allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", ],
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#  plugin feature routers
app.include_router(plugin_auth_router, prefix="/plugin", tags=["Plugin Auth"])
app.include_router(projects_router, prefix="/plugin", tags=["Plugin Projects"])
app.include_router(ingest_router, prefix="/plugin", tags=["Plugin Ingest"])
app.include_router(token_router, prefix="/plugin", tags=["Plugin Token"])
app.include_router(plugin_chat_router, prefix="/plugin", tags=["Plugin Chat"])

#  main application routers
app.include_router(status_router, tags=["Status"])
app.include_router(auth_router, tags=["Authentication"])
app.include_router(sessions_router, tags=["Sessions"])
app.include_router(chat_router, tags=["Chat"])
app.include_router(upload_router, tags=["Upload"])
app.include_router(playground_router, tags=["Playground"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8008)