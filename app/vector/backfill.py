## run it using docker-compose exec app python app/vector/backfill.py
import asyncio
from sqlalchemy import select
from app.db.base import AsyncSessionLocal
from app.db import models
from app.vector.upsert import upsert_embedding_for_book


async def backfill_all_books():
    async with AsyncSessionLocal() as db:
        # Fetch all book IDs
        print("Fetching all book IDs from the database...")
        result = await db.execute(select(models.Book.id))
        book_ids = [row[0] for row in result.all()]

        print(f"Found {len(book_ids)} books. Starting backfill...")

        for idx, book_id in enumerate(book_ids, start=1):
            try:
                await upsert_embedding_for_book(book_id, db)
                print(f"[{idx}/{len(book_ids)}] Embedded book_id={book_id}")
            except Exception as e:
                print(f"Error embedding book_id={book_id}: {e}")

        print("Backfill completed.")


if __name__ == "__main__":
    asyncio.run(backfill_all_books())
