import sys
import os

# Add project root to PYTHONPATH
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# from asgi_lifespan import LifespanManager
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import get_db
from app.db.models import Base

    
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
TEST_POSTGRES_DB = os.getenv("TEST_POSTGRES_DB")

TEST_DATABASE_URL = (
    f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@postgres:5432/{TEST_POSTGRES_DB}"
)

@pytest_asyncio.fixture(scope="session")
async def prepare_database():
    engine_test = create_async_engine(
        TEST_DATABASE_URL,
        future=True,
        poolclass=NullPool,  
    )
    TestingSessionLocal = sessionmaker(
        bind=engine_test,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    # Override dependency here
    async def override_get_db():
        async with TestingSessionLocal() as session:
            yield session

    # Override DB dependency
    app.dependency_overrides[get_db] = override_get_db

    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine_test.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine_test.dispose()



@pytest_asyncio.fixture
async def client(prepare_database):
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest_asyncio.fixture
async def auth_headers(client):
    # Register
    await client.post("/auth/register", json={
        "username": "test1",
        "password": "test#123",
        "role": "admin"
    })

    # Login (OAuth2 form)
    resp = await client.post(
        "/auth/login",
        json={
            "username": "test1",
            "password": "test#123"
        }
    )

    token = resp.json()["access_token"]
    assert token is not None

    return {
        "Authorization": f"Bearer {token}"
    }
