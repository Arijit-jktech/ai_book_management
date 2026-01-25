import weaviate
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.embedding_service import EmbeddingService
from app.vector.utils import build_combined_text
from app.db import models
import uuid

WEAVIATE_URL = "http://weaviate:8080"

embedding_service = EmbeddingService()

def book_uuid(book_id: int) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"book-{book_id}"))

async def upsert_embedding_for_book(book_id: int, db: AsyncSession):
    """
    Rebuild embedding for a book whenever its semantic data changes.
    """

    # 1. Fetch book
    result = await db.execute(
        select(models.Book).where(models.Book.id == book_id)
    )
    book = result.scalar_one_or_none()
    if not book:
        return

    # Fetch reviews
    result = await db.execute(
        select(models.Review)
        .where(models.Review.book_id == book_id)
        # .order_by(models.Review.id.desc())
        # .limit(10)
    )
    reviews = result.scalars().all()

    # Compute avg rating
    avg_result = await db.execute(
        select(func.avg(models.Review.rating)).where(models.Review.book_id == book_id)
    )
    avg_rating = avg_result.scalar()
    avg_rating = float(avg_rating) if avg_rating else 0.0

    # Build combined text
    combined_text = build_combined_text(book, reviews, avg_rating)

    #  Generate embedding
    vector = embedding_service.embed_text(combined_text)

    #  Upsert into Weaviate
    client = weaviate.Client(WEAVIATE_URL)

    data_object = {
        "book_id": book.id,
        "title": book.title,
        "genre": book.genre,
        "avg_rating": avg_rating,
        "review_count": len(reviews),
        "combined_text": combined_text,
    }

    # Use book_id as UUID so updates overwrite
    client.data_object.replace(
        data_object=data_object,
        class_name="BookEmbedding",
        uuid=book_uuid(book.id),
        vector=vector,
    )
