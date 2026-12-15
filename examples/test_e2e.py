"""
E2E-тест: сквозной сценарий пользователя
Регистрация → Логин → Создание категории → Создание задачи →
Смена статуса → Получение задач → Удаление задачи → Удаление категории
"""

import pytest
import uuid
from httpx import AsyncClient, ASGITransport
from src.main import app


@pytest.mark.asyncio
async def test_full_user_scenario():
    """Полный сценарий: регистрация, создание категории и задачи, смена статуса, удаление"""
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Регистрация
        unique_login = f"e2e_user_{uuid.uuid4().hex[:8]}"
        register_response = await client.post(
            "/auth/register",
            json={
                "first_name": "E2E",
                "last_name": "Test",
                "login": unique_login,
                "password": "e2epass123",
            },
        )
        assert (
            register_response.status_code == 201
        ), f"Регистрация провалилась: {register_response.json()}"

        # 2. Логин
        login_response = await client.post(
            "/auth/login",
            data={"username": unique_login, "password": "e2epass123"},
        )
        assert (
            login_response.status_code == 200
        ), f"Логин провалился: {login_response.json()}"

        token = login_response.json()["access_token"]
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        # 3. Создание категории
        category_response = await client.post(
            "/categories/",
            json={"name": f"E2E_Category_{uuid.uuid4().hex[:6]}"},
            headers=headers,
        )
        assert (
            category_response.status_code == 201
        ), f"Создание категории провалилось: {category_response.json()}"

        category_id = category_response.json()["id"]
        category_name = category_response.json()["name"]

        # 4. Создание задачи
        task_response = await client.post(
            "/tasks/",
            json={
                "name": f"E2E_Task_{uuid.uuid4().hex[:6]}",
                "description": "E2E test task",
                "id_category": category_id,
            },
            headers=headers,
        )
        assert (
            task_response.status_code == 201
        ), f"Создание задачи провалилось: {task_response.json()}"

        task_id = task_response.json()["id"]
        assert (
            task_response.json()["status"] == 0
        ), "Задача должна быть не выполнена (status=0)"

        # 5. Смена статуса задачи (отметить выполненной)
        status_response = await client.patch(
            f"/tasks/{task_id}/status",
            params={"new_status": 1},
            headers=headers,
        )
        assert (
            status_response.status_code == 200
        ), f"Смена статуса провалилась: {status_response.json()}"
        assert status_response.json()["status"] == 1, "Статус должен быть 1 (выполнено)"

        # 6. Получение списка задач с фильтрацией по статусу
        tasks_response = await client.get(
            "/tasks/",
            params={"status": 1},
            headers=headers,
        )
        assert (
            tasks_response.status_code == 200
        ), f"Получение задач провалилось: {tasks_response.json()}"

        tasks = tasks_response.json()
        assert len(tasks) >= 1, "Должна быть хотя бы одна выполненная задача"

        # Проверяем, что наша задача есть в списке
        task_ids = [t["id"] for t in tasks]
        assert task_id in task_ids, "Наша задача должна быть в списке выполненных"

        # 7. Получение списка задач с пагинацией
        paginated_response = await client.get(
            "/tasks/",
            params={"skip": 0, "limit": 10},
            headers=headers,
        )
        assert paginated_response.status_code == 200
        assert (
            len(paginated_response.json()) <= 10
        ), "Пагинация должна ограничивать количество"

        # 8. Удаление задачи
        delete_task_response = await client.delete(
            f"/tasks/{task_id}",
            headers=headers,
        )
        assert (
            delete_task_response.status_code == 204
        ), f"Удаление задачи провалилось: {delete_task_response.status_code}"

        # Проверяем, что задача удалена
        get_deleted_task = await client.get(f"/tasks/{task_id}", headers=headers)
        assert (
            get_deleted_task.status_code == 404
        ), "Удалённая задача не должна находиться"

        # 9. Удаление категории
        delete_category_response = await client.delete(
            f"/categories/{category_id}",
            headers=headers,
        )
        assert (
            delete_category_response.status_code == 204
        ), f"Удаление категории провалилось: {delete_category_response.status_code}"

        # Проверяем, что категория удалена
        get_deleted_category = await client.get(
            f"/categories/{category_id}", headers=headers
        )
        assert (
            get_deleted_category.status_code == 404
        ), "Удалённая категория не должна находиться"

        # 10. Проверка, что задачи удалённой категории тоже недоступны
        final_tasks = await client.get(
            "/tasks/",
            params={"category_id": category_id},
            headers=headers,
        )
        assert final_tasks.status_code == 200
        assert (
            len(final_tasks.json()) == 0
        ), "После удаления категории задач не должно быть"
