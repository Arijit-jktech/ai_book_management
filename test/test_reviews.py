import pytest

@pytest.mark.asyncio
async def test_add_review(client, auth_headers):
    resp = await client.post("/books", json=[{
        "title": "Review Book",
        "author": "Author",
        "genre": "Drama",
        'year_published': 2023,
        "summary": "Review test"
    }], headers=auth_headers)

    assert resp.status_code == 201
    book_id = resp.json()[0]["id"]

    resp = await client.post(
        f"/books/{book_id}/reviews",
        json={"rating": 4, "review_text": "Nice book"},
        headers=auth_headers,
    )

    assert resp.status_code == 201, resp.text

