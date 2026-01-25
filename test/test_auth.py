import pytest

@pytest.mark.asyncio
async def test_register_and_login(client):
    # Register
    resp = await client.post("/auth/register", json={
        "username": "test1",
        "password": "test#123",
        "role": "admin"
    })
    assert resp.status_code == 200

    # Login
    resp = await client.post("/auth/login", json={
        "username": "test1",
        "password": "test#123"
    })
    assert resp.status_code == 200


    data = resp.json()
    assert "access_token" in data

