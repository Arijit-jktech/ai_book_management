from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.vector.upsert import upsert_embedding_for_book

from app.db.base import get_db
from app.db import models
from app.db.schemas import ReviewCreate, ReviewRead
from app.api.deps import get_current_user

router = APIRouter(prefix="/books", tags=["reviews"])

# Add a review for a book
@router.post("/{book_id}/reviews", response_model=ReviewRead, status_code=status.HTTP_201_CREATED)
async def add_review(
    book_id: int,
    review: ReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    response: Response = None,
):
    # Check book exists
    result = await db.execute(
        select(models.Book).where(models.Book.id == book_id)
    )
    book = result.scalar_one_or_none()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Check if user already reviewed the book; if so, update it
    result = await db.execute(
        select(models.Review).where(
            models.Review.book_id == book_id,
            models.Review.user_id == current_user.id,
        )
    )
    db_review = result.scalar_one_or_none()

    if db_review:
        db_review.review_text = review.review_text
        db_review.rating = review.rating
        db.add(db_review)
        await db.commit()
        await db.refresh(db_review)
        if response is not None:
            response.status_code = status.HTTP_200_OK
        return db_review

    # Create new review
    db_review = models.Review(
        book_id=book_id,
        user_id=current_user.id,
        review_text=review.review_text,
        rating=review.rating,
    )

    db.add(db_review)
    await db.commit()
    await db.refresh(db_review)

    await upsert_embedding_for_book(book_id, db)

    return db_review

# Get reviews for a book
@router.get("/{book_id}/reviews", response_model=list[ReviewRead])
async def get_reviews(
    book_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Check book exists
    result = await db.execute(
        select(models.Book).where(models.Book.id == book_id)
    )
    book = result.scalar_one_or_none()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Fetch reviews
    result = await db.execute(
        select(models.Review).where(models.Review.book_id == book_id)
    )
    reviews = result.scalars().all()

    return reviews

