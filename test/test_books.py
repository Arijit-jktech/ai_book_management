import pytest

@pytest.mark.asyncio
async def test_create_and_get_book(client,auth_headers):
    # Create book
    resp = await client.post("/books", json=[{
        "title": "Test Book",
        "author": "Test Author",
        "genre": "Fiction",
        'year_published': 2023,
        "summary": "A test book"
    }], headers=auth_headers)
    assert resp.status_code == 201, resp.text

    book = resp.json()
    book_id = book[0]["id"]

    # Get book
    resp = await client.get(f"/books/{book_id}", headers=auth_headers)
    assert resp.status_code == 200

    data = resp.json()
    assert data["title"] == "Test Book"

