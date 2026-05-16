"""
AI-Powered Incident Root Cause Analyzer - Python Agent Service
Main application entry point with FastAPI server
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
from dotenv import load_dotenv

from api.routes import incident_router, health_router
from config.settings import Settings
from rag.vector_store import VectorStoreManager

# Load environment variables
load_dotenv()

# Initialize settings
settings = Settings()

# Configure logger
logger.add(
    settings.LOG_FILE,
    rotation="500 MB",
    retention="10 days",
    level=settings.LOG_LEVEL
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("Starting AI-Powered Incident Root Cause Analyzer Agent Service")
    
    # Initialize vector store
    try:
        vector_store_manager = VectorStoreManager()
        await vector_store_manager.initialize()
        app.state.vector_store = vector_store_manager
        logger.info("Vector store initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize vector store: {e}")
        raise
    
    yield
    
    # Cleanup
    logger.info("Shutting down Agent Service")


# Create FastAPI application
app = FastAPI(
    title="Incident Root Cause Analyzer - Agent Service",
    description="AI-powered agent orchestration service using LangChain and LangGraph",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, prefix="/api/health", tags=["Health"])
app.include_router(incident_router, prefix="/api/incidents", tags=["Incidents"])


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)}
    )


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Incident Root Cause Analyzer - Agent Service",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.API_RELOAD,
        log_level=settings.LOG_LEVEL.lower()
    )

 
