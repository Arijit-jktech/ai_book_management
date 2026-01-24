import json
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.base import get_db
from app.db import models
from app.api.deps import get_current_user
from app.core.cache import redis

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

# Get book recommendations based on user's reading history
@router.get("")
async def get_recommendations(
    genre: str | None = None,
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Build cache key (user-specific + params)
    cache_key = f"recommendations:{current_user.id}:{genre}:{limit}"

    # 1. Try Redis cache
    cached = await redis.get(cache_key)
    if cached:
        return {
            "source": "cache",
            "recommendations": json.loads(cached),
        }

    # 2. Compute recommendations from DB
    query = select(models.Book)
    if genre:
        query = query.where(models.Book.genre == genre)

    result = await db.execute(query.limit(limit))
    books = result.scalars().all()

    recommendations = [
        {
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "genre": b.genre,
        }
        for b in books
    ]

    # 3. Store in Redis (TTL = 10 minutes)
    await redis.set(
        cache_key,
        json.dumps(recommendations),
        ex=600,
    )

    return {
        "source": "db",
        "recommendations": recommendations,
    }

