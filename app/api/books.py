from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.vector.upsert import upsert_embedding_for_book
from app.vector.delete import delete_embedding_for_book
from typing import List

from app.db.base import get_db
from app.db import models
from app.db.schemas import BookCreate, BookUpdate, BookRead
from app.api.deps import get_current_user

router = APIRouter(prefix="/books", tags=["books"])

# add new book only -admin users
@router.post("", response_model=List[BookRead], status_code=status.HTTP_201_CREATED)
async def create_books(
    books: List[BookCreate],
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Only allow admin users to add books
    if not hasattr(current_user, "role") or current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can add books",
        )

    created_books = []
    titles = [book.title for book in books]
    # Check for duplicate titles in the request
    if len(set(titles)) != len(titles):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Duplicate book titles in request.",
        )

    # Check if any of the books already exist in the DB
    result = await db.execute(select(models.Book.title).where(models.Book.title.in_(titles)))
    existing_titles = set(result.scalars().all())
    if existing_titles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Books with these titles already exist: {', '.join(existing_titles)}",
        )

    db_books = []
    for book in books:
        db_book = models.Book(
            title=book.title,
            author=book.author,
            genre=book.genre,
            year_published=book.year_published,
        )
        db.add(db_book)
        db_books.append(db_book)

    await db.commit()
    # Refresh and upsert embeddings
    for db_book in db_books:
        await db.refresh(db_book)
        await upsert_embedding_for_book(db_book.id, db)
        created_books.append(db_book)

    return created_books

# Get all books
@router.get("", response_model=list[BookRead], status_code=status.HTTP_200_OK)
async def get_books(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(select(models.Book))
    books = result.scalars().all()
    return books

# Get book by ID
@router.get("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK)
async def get_book(
    book_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(models.Book).where(models.Book.id == book_id)
    )
    book = result.scalar_one_or_none()

    if not book:
        raise HTTPException(
            status_code=404,
            detail="Book not found",
        )
    return book

#update book by ID
@router.put("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK)
async def update_book(
    book_id: int,
    book_update: BookUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(models.Book).where(models.Book.id == book_id)
    )
    db_book = result.scalar_one_or_none()

    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")


    # Only allow admin users to update books
    if not hasattr(current_user, "role") or current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can update books",
        )

    # Update only the fields provided (allow partial updates)
    if book_update.title is not None:
        db_book.title = book_update.title
    if book_update.author is not None:
        db_book.author = book_update.author
    if book_update.genre is not None:
        db_book.genre = book_update.genre
    if book_update.year_published is not None:
        db_book.year_published = book_update.year_published
    if book_update.summary is not None:
        db_book.summary = book_update.summary

    await db.commit()
    await db.refresh(db_book)

    await upsert_embedding_for_book(db_book.id, db)
    return db_book

# Delete book by ID
@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(models.Book).where(models.Book.id == book_id)
    )
    db_book = result.scalar_one_or_none()

    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Only allow admin users to delete books
    if not hasattr(current_user, "role") or current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can delete books",
        )

    await db.delete(db_book)
    await db.commit()
    delete_embedding_for_book(book_id)
    return None

