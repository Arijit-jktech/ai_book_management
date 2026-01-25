from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.db.base import get_db, engine, Base
from app.db import models  
from app.api.auth import router as auth_router
from app.api.books import router as books_router
from app.api.reviews import router as reviews_router
from app.api.summary import router as llm_router
from app.api.recommendations import router as recommendations_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Create Weaviate schema (only once)
    # from app.vector.schema import create_schema
    # create_schema()

    # import weaviate
    # client = weaviate.Client("http://weaviate:8080")
    # client.schema.delete_class("BookEmbedding") ## to delete existing schema


    yield

app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

# Include auth routes
app.include_router(auth_router)
# Include Book routes
app.include_router(books_router)
# Include Book Review routes
app.include_router(reviews_router)
# LLm 
app.include_router(llm_router)
# Recommendation routes
app.include_router(recommendations_router)

@app.get("/")
async def root():
    return {"status": "ok", "message": "Book AI System is running"}
