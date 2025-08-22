import pytest
import asyncio
from httpx import AsyncClient
from app.main import app
from app.database import database
from app.redis_client import redis_client

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture(scope="session")
async def client():
    """Create test client"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client

@pytest.fixture(autouse=True)
async def setup_teardown():
    """Setup and teardown for each test"""
    # Setup: Clear redis cache before each test
    if redis_client.redis:
        await redis_client.redis.flushdb()
    yield
    # Teardown: Clean up if needed