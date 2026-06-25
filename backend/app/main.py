from __future__ import annotations
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers.recipe import router as recipe_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm up vector store on startup
    logger.info("Initializing vector store (loading cookbooks)...")
    from app.services.vector_store import get_vector_store
    get_vector_store()
    logger.info("✅ Vector store ready")
    yield
    logger.info("Shutting down Recipe Archaeologist")


app = FastAPI(
    title="Recipe Archaeologist API",
    description="Reconstruct historical recipes from ancient cookbooks using multi-agent AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipe_router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "recipe-archaeologist"}
