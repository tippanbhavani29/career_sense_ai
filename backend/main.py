import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.config import get_settings
from backend.database import init_db
from backend.ml.ml_service import MLService
from backend.routers import auth, chat, assessment, campaign, dashboard
from backend.routers.career import (
    domain_router, confidence_router, recommend_router,
    skill_gap_router, roadmap_router, progress_router,
    post_test_router, explain_router
)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 CareerSense AI starting up...")
    try:
        await init_db()
        logger.info("✅ Database initialized")
    except Exception as e:
        logger.error(f"⚠️ DB init failed (continuing): {e}")

    try:
        MLService.load_model()
        logger.info("✅ ML model loaded")
    except Exception as e:
        logger.error(f"⚠️ ML model load failed (using heuristics): {e}")

    yield
    logger.info("CareerSense AI shutting down...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered career guidance platform",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# Health check
@app.get("/health")
async def health():
    return {"status": "ok", "service": settings.APP_NAME, "version": settings.APP_VERSION}


# Include routers
app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(assessment.router)
app.include_router(campaign.router)
app.include_router(dashboard.router)
app.include_router(domain_router)
app.include_router(confidence_router)
app.include_router(recommend_router)
app.include_router(skill_gap_router)
app.include_router(roadmap_router)
app.include_router(progress_router)
app.include_router(post_test_router)
app.include_router(explain_router)

logger.info("All routers registered")
