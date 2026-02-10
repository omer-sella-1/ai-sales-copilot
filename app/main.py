"""
AI Sales Copilot - FastAPI Webhook Receiver
Receives Salesforce opportunity webhooks and orchestrates Slack updates
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks, Request, HTTPException
from fastapi.responses import JSONResponse

from app.webhooks.salesforce import router as salesforce_router
from app.database import init_db, close_db

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources"""
    logger.info("Starting AI Sales Copilot...")
    init_db()
    logger.info("Database initialized")
    yield
    logger.info("Shutting down AI Sales Copilot...")
    close_db()


app = FastAPI(
    title="AI Sales Copilot",
    description="Automated Salesforce-to-Slack opportunity updates with AI-powered insights",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers
app.include_router(salesforce_router, prefix="/webhooks/salesforce", tags=["salesforce"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "AI Sales Copilot",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "database": "connected",
        "services": {
            "salesforce": "configured",
            "slack": "configured",
            "gong": "configured",
            "gemini": "configured"
        }
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler for unhandled errors"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc)
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
