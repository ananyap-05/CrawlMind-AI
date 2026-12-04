"""
CrawlMind AI - FastAPI Application Entrypoint
Autonomous AI Research, Intelligent Multithreaded Web Crawling & Knowledge Discovery Platform
"""

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db.session import engine, Base
import app.models  # Registers all SQLAlchemy models
from app.api.router import api_router
from app.api.websocket_hub import ws_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure tables are ready and set WebSocket event loop
    Base.metadata.create_all(bind=engine)
    loop = asyncio.get_running_loop()
    ws_manager.set_event_loop(loop)
    print(f"[{settings.PROJECT_NAME}] Database ready & WebSocket hub initialized.")
    yield
    print(f"[{settings.PROJECT_NAME}] Shutting down cleanly.")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Intelligent Multithreaded Web Crawling and Autonomous Research Intelligence System",
    lifespan=lifespan
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API V1 routes
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Real-time bidirectional WebSocket channel for live crawler studio telemetry."""
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection open; receive client pings or control commands
            data = await websocket.receive_text()
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


@app.get("/")
def root():
    return {
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "operational",
        "docs_url": "/docs"
    }
