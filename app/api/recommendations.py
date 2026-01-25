import json
from unittest import result
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,func

from app.db.base import get_db
from app.db import models
from app.api.deps import get_current_user
from app.core.cache import redis
from fastapi import Body
import weaviate
from app.services.embedding_service import EmbeddingService
from app.services.intent_service import parse_user_intent

router = APIRouter(prefix="/recommendations", tags=["recommendations"])
WEAVIATE_URL = "http://weaviate:8080"
embedding_service = EmbeddingService()

@router.post("")
async def get_recommendations(
    user_input: str = Body(..., embed=True, description="User input text for recommendations"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # # Build cache key (user-specific + input)
    cache_key = f"recommendations:{current_user.id}:{user_input}"
    
    #  Try Redis cache
    cached = await redis.get(cache_key)
    if cached:
        return {
            "source": "cache",
            "recommendations": json.loads(cached),
        }
    
    # Check if any books exist in the database before proceeding
    book_count = await db.scalar(select(func.count()).select_from(models.Book))
    if not book_count:
        return {"recommendations": [], "message": "No books available in the database."}
    
    # Parse intent using LLM
    intent = parse_user_intent(user_input)

    preferred_genres = intent.get("preferred_genres", [])
    excluded_genres = intent.get("excluded_genres", [])
    keywords = intent.get("keywords", [])

    # Build semantic query (positive part only)
    if keywords:
        semantic_query = " ".join(keywords)
    else:
        semantic_query = user_input

    query_vector = embedding_service.embed_text(semantic_query)

    client = weaviate.Client(WEAVIATE_URL)
    query = (
        client.query
        .get("BookEmbedding", ["book_id", "title", "genre", "avg_rating", "review_count"])
        .with_near_vector({"vector": query_vector})
        .with_limit(3)
    )

    # Apply EXCLUDED GENRE FILTER
    if excluded_genres:
        if len(excluded_genres) == 1:
            where_filter = {
                "path": ["genre"],
                "operator": "NotEqual",
                "valueText": excluded_genres[0],
            }
        else:
            where_filter = {
                "operator": "And",
                "operands": [
                    {
                        "path": ["genre"],
                        "operator": "NotEqual",
                        "valueText": genre,
                    } for genre in excluded_genres
                ]
            }
        query = query.with_where(where_filter)
        print("Applied excluded genres filter:", where_filter)
    
    # Execute vector search
    result = query.do()

    objects = result["data"]["Get"]["BookEmbedding"]
    if not objects:
        return {"recommendations": []}
    
    candidate_ids = [obj["book_id"] for obj in objects]

    stmt = select(models.Book).where(models.Book.id.in_(candidate_ids))
    # Double safety filter in SQL also
    if excluded_genres:
        stmt = stmt.where(models.Book.genre.notin_(excluded_genres))
    result = await db.execute(stmt)
    books = result.scalars().all()
    book_map = {b.id: b for b in books}


    # Re-rank using avg_rating + review_count
    scored = []
    total = len(objects)
    for idx,obj in enumerate(objects):
        b = book_map.get(obj["book_id"])
        if not b:
            continue

        # Semantic rank from vector position (higher is better)
        semantic_rank = 1.0 - (idx / total)
        # Neutral defaults
        rating = obj["avg_rating"] or 3.0
        review_count = obj["review_count"] or 0
        rating_score = rating / 5.0
        review_score = min(review_count / 10.0, 1.0)
        score = (
            0.6 * semantic_rank +
            0.3 * rating_score +
            0.1 * review_score
        )
        scored.append({
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "genre": b.genre,
            "avg_rating": obj["avg_rating"],
            "review_count": obj["review_count"],
            "score": round(score, 3),
        })

    # Sort by final score
    scored.sort(key=lambda x: x["score"], reverse=True)
    recommendations ={
        "source": "vector_db",
        "recommendations": scored,
    }

    # Store in Redis (TTL = 10 minutes)
    await redis.set(
        cache_key,
        json.dumps(recommendations),
        ex=600,
    )

    return recommendations

