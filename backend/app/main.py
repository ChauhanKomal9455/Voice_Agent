import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.config import settings
from app.database import connect_db, close_db, get_db
from app.seed import seed_database
from app.routes import companies, customers, campaigns, webhooks, call_logs

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_db()
    db = get_db()
    await seed_database(db)
    logger.info("Application started")
    yield
    # Shutdown
    await close_db()
    logger.info("Application stopped")


app = FastAPI(
    title="Voice Agent Orchestrator",
    description="Multi-Tenant Agentic Voice AI SaaS",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(companies.router)
app.include_router(customers.router)
app.include_router(campaigns.router)
app.include_router(webhooks.router)
app.include_router(call_logs.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "voice-agent-orchestrator"}


# Serve frontend static files (built React app)
frontend_dist = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        index = os.path.join(frontend_dist, "index.html")
        return FileResponse(index)
