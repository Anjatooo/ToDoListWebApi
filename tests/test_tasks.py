import uuid
import pytest


@pytest.mark.asyncio
async def test_create_task(client, auth_headers, test_category):
    """Создание задачи"""
    response = await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "Test description",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["uuid_category"] == test_category["id"]


@pytest.mark.asyncio
async def test_create_task_invalid_category(client, auth_headers):
    """Создание задачи с несуществующей категорией"""
    fake_category_id = str(uuid.uuid4())
    response = await client.post(
        "/tasks/",
        json={
            "name": "BadTask",
            "description": "desc",
            "id_category": fake_category_id,
        },
        headers=auth_headers,
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_all_tasks(client, auth_headers, test_category):
    """Получение списка задач"""
    # Создаём задачу
    await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )

    response = await client.get("/tasks/", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


@pytest.mark.asyncio
async def test_get_task_by_id(client, auth_headers, test_category):
    """Получение задачи по ID"""
    create_resp = await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    response = await client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.asyncio
async def test_update_task(client, auth_headers, test_category):
    """Обновление задачи"""
    create_resp = await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "old desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    response = await client.put(
        f"/tasks/{task_id}",
        json={
            "name": "UpdatedTask",
            "description": "new desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "UpdatedTask"


@pytest.mark.asyncio
async def test_delete_task(client, auth_headers, test_category):
    """Удаление задачи"""
    create_resp = await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]

    response = await client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 204

    get_resp = await client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert get_resp.status_code == 404


@pytest.mark.asyncio
async def test_filter_tasks_by_status(client, auth_headers, test_category):
    """Фильтрация задач по статусу"""
    await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )

    response = await client.get("/tasks/?status=0", headers=auth_headers)
    assert response.status_code == 200
    for task in response.json():
        assert task["status"] == 0


@pytest.mark.asyncio
async def test_filter_tasks_by_category(client, auth_headers, test_category):
    """Фильтрация задач по категории"""
    await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )

    response = await client.get(
        f"/tasks/?category_id={test_category['id']}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    for task in response.json():
        assert task["uuid_category"] == test_category["id"]


@pytest.mark.asyncio
async def test_pagination(client, auth_headers, test_category):
    """Пагинация задач"""
    for _ in range(3):
        await client.post(
            "/tasks/",
            json={
                "name": f"Task_{uuid.uuid4().hex[:6]}",
                "description": "desc",
                "id_category": test_category["id"],
            },
            headers=auth_headers,
        )

    response = await client.get("/tasks/?skip=0&limit=2", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) <= 2


@pytest.mark.asyncio
async def test_change_task_status(client, auth_headers, test_category):
    """Смена статуса задачи через PATCH"""
    create_resp = await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
        },
        headers=auth_headers,
    )
    task_id = create_resp.json()["id"]
    assert create_resp.json()["status"] == 0

    response = await client.patch(
        f"/tasks/{task_id}/status",
        params={"new_status": 1},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == 1

    response = await client.patch(
        f"/tasks/{task_id}/status",
        params={"new_status": 0},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == 0


@pytest.mark.asyncio
async def test_create_task_with_priority(client, auth_headers, test_category):
    """Создание задачи с приоритетом"""
    response = await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
            "priority": 2,
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["priority"] == 2


@pytest.mark.asyncio
async def test_sort_tasks_by_priority(client, auth_headers, test_category):
    """Сортировка задач по приоритету"""
    await client.post(
        "/tasks/",
        json={
            "name": "LowPriority",
            "description": "desc",
            "id_category": test_category["id"],
            "priority": 0,
        },
        headers=auth_headers,
    )
    await client.post(
        "/tasks/",
        json={
            "name": "HighPriority",
            "description": "desc",
            "id_category": test_category["id"],
            "priority": 2,
        },
        headers=auth_headers,
    )

    response = await client.get("/tasks/?sort_by=priority", headers=auth_headers)
    assert response.status_code == 200
    tasks = response.json()
    assert len(tasks) >= 2

    assert tasks[0]["priority"] >= tasks[-1]["priority"]

@pytest.mark.asyncio
async def test_filter_tasks_by_status_and_category(client, auth_headers, test_category):
    """Фильтрация задач по статусу и категории одновременно"""
    # Создаём задачи с разными статусами
    await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
            "priority": 1,
        },
        headers=auth_headers,
    )
    
    # Создаём вторую задачу в другой категории
    category2_response = await client.post(
        "/categories/",
        json={"name": f"TestCategory_{uuid.uuid4().hex[:6]}"},
        headers=auth_headers,
    )
    category2_id = category2_response.json()["id"]
    
    await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": category2_id,
            "priority": 2,
        },
        headers=auth_headers,
    )
    
    # Фильтруем по статусу и категории одновременно
    response = await client.get(
        f"/tasks/?status=0&category_id={test_category['id']}",
        headers=auth_headers,
    )
    assert response.status_code == 200
    tasks = response.json()
    
    # Все задачи должны быть из test_category и со статусом 0
    for task in tasks:
        assert task["uuid_category"] == test_category["id"]
        assert task["status"] == 0

@pytest.mark.asyncio
async def test_create_task_with_due_date_timezone(client, auth_headers, test_category):
    """Создание задачи с due_date содержащим timezone (как шлёт реальный клиент)"""
    response = await client.post(
        "/tasks/",
        json={
            "name": f"Task_{uuid.uuid4().hex[:6]}",
            "description": "desc",
            "id_category": test_category["id"],
            "priority": 1,
            "due_date": "2026-12-31T23:59:59.000Z",  
        },
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["due_date"] is not None