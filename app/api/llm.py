from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.base import get_db
from app.db import models
from app.api.deps import get_current_user
from app.services.llm_service import LLMService

router = APIRouter(tags=["llm"])

_llm_service = None
def get_llm_service():
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service

@router.post("/generate-summary")
async def generate_summary(
    payload: dict,
    current_user=Depends(get_current_user),
):
    text = payload.get("text")
    if not text:
        raise HTTPException(status_code=400, detail="Missing 'text' field")

    prompt = f"Summarize the following content in 5-6 lines:\n{text}"

    summary = await get_llm_service().generate_summary(prompt)
    return {"summary": summary}


@router.get("/books/{book_id}/summary")
async def get_book_summary(
    book_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(models.Book).where(models.Book.id == book_id))
    book = result.scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    result = await db.execute(select(models.Review).where(models.Review.book_id == book_id))
    reviews = result.scalars().all()

    avg_result = await db.execute(
        select(func.avg(models.Review.rating)).where(models.Review.book_id == book_id)
    )
    avg_rating = avg_result.scalar()
    avg_rating = round(float(avg_rating), 2) if avg_rating else None

    review_texts = "\n".join([f"- {r.review_text} (rating: {r.rating})" for r in reviews])

    prompt = f"""
        Book Title: {book.title}
        Author: {book.author}

        Existing Summary:
        {book.summary or "No summary yet."}

        User Reviews:
        {review_texts}

        Generate a concise summary of this book and the overall user sentiment.
    """

    llm_summary = await get_llm_service().generate_summary(prompt)

    return {
        "book_id": book.id,
        "title": book.title,
        "average_rating": avg_rating,
        "llm_summary": llm_summary,
        "total_reviews": len(reviews),
    }