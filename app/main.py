"""
FastAPI application factory and configuration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.db import init_db
from app.routes import router as document_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""

    app = FastAPI(
        title="Smart Legal Document Manager",
        description="Track changes in legal documents with version control and intelligent diff comparison",
        version="1.0.0",
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Initialize database on startup
    @app.on_event("startup")
    async def startup():
        logger.info("Initializing database...")
        init_db()
        logger.info("Database initialized")

    # Include routers
    app.include_router(document_router)

    # Health check endpoint
    @app.get("/health")
    async def health_check():
        return {"status": "ok"}

    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "message": "Smart Legal Document Manager API",
            "docs": "/docs",
            "version": "1.0.0",
        }

    return app


# Create the app instance
app = create_app()
