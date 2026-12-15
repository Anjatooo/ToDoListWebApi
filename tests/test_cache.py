import pytest
import uuid
from httpx import AsyncClient, ASGITransport
from src.main import app


@pytest.mark.asyncio
async def test_tasks_caching(client, auth_headers, test_category):
    """Проверка кэширования списка задач"""
    await client.post(
        "/tasks/",
        json={
            "name": f"CacheTask_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
            "priority": 1,
        },
        headers=auth_headers,
    )
    
    response1 = await client.get("/tasks/", headers=auth_headers)
    assert response1.status_code == 200
    
    response2 = await client.get("/tasks/", headers=auth_headers)
    assert response2.status_code == 200
    assert response1.json() == response2.json()