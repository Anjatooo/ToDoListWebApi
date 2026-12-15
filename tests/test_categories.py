import uuid
import pytest


@pytest.mark.asyncio
async def test_create_category(client, auth_headers):
    """Создание категории"""
    response = await client.post(
        "/categories/",
        json={"name": f"Work_{uuid.uuid4().hex[:6]}"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["name"].startswith("Work_")


@pytest.mark.asyncio
async def test_create_duplicate_category(client, auth_headers):
    """Создание категории с дублирующимся именем"""
    name = f"Unique_{uuid.uuid4().hex[:6]}"

    await client.post("/categories/", json={"name": name}, headers=auth_headers)
    response = await client.post(
        "/categories/", json={"name": name}, headers=auth_headers
    )

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_all_categories(client, auth_headers, test_category):
    """Получение списка категорий"""
    response = await client.get("/categories/", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) >= 1


@pytest.mark.asyncio
async def test_get_category_by_id(client, auth_headers, test_category):
    """Получение категории по ID"""
    category_id = test_category["id"]
    response = await client.get(f"/categories/{category_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == category_id


@pytest.mark.asyncio
async def test_update_category(client, auth_headers, test_category):
    """Обновление категории"""
    category_id = test_category["id"]
    new_name = f"Updated_{uuid.uuid4().hex[:6]}"

    response = await client.put(
        f"/categories/{category_id}",
        json={"name": new_name},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == new_name


@pytest.mark.asyncio
async def test_delete_category(client, auth_headers, test_category):
    """Удаление категории"""
    category_id = test_category["id"]
    response = await client.delete(f"/categories/{category_id}", headers=auth_headers)
    assert response.status_code == 204

    get_response = await client.get(f"/categories/{category_id}", headers=auth_headers)
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_unauthorized_access(client):
    """Доступ без токена должен возвращать 401"""
    response = await client.get("/categories/")
    assert response.status_code == 401
