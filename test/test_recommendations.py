import pytest
from unittest.mock import patch
@pytest.mark.asyncio
async def test_recommendations_exclude_genre(client, auth_headers):

    await client.post("/books", json=[{
        "title": "Let Us C",
        "author": "Yashwant",
        "genre": "Coding",
        'year_published': 2023,
        "summary": "C programming"
    },{
        "title": "Life Story",
        "author": "Someone",
        "genre": "Motivation",
        'year_published': 2023,
        "summary": "Inspirational"
    }], headers=auth_headers)

    with patch("app.services.intent_service.parse_user_intent") as mock_intent:
        mock_intent.return_value = {
            "preferred_genres": [],
            "excluded_genres": ["Coding"],
            "keywords": ["life"],
            "level": None,
        }

        resp = await client.post(
            "/recommendations",
            json={"user_input": "do not suggest coding books"},
            headers=auth_headers,
        )

        assert resp.status_code == 200, resp.text
