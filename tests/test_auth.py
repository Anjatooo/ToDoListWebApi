import uuid
import pytest


@pytest.mark.asyncio
async def test_register_success(client):
    """Успешная регистрация"""
    unique_login = f"user_{uuid.uuid4().hex[:8]}"
    response = await client.post("/auth/register", json={
        "first_name": "Ivan",
        "last_name": "Petrov",
        "login": unique_login,
        "password": "strongpass123",
    })
    assert response.status_code == 201
    assert response.json()["message"] == "Пользователь успешно зарегистрирован"


@pytest.mark.asyncio
async def test_register_duplicate_login(client):
    """Регистрация с уже существующим логином"""
    unique_login = f"user_{uuid.uuid4().hex[:8]}"

    await client.post("/auth/register", json={
        "first_name": "Ivan",
        "last_name": "Petrov",
        "login": unique_login,
        "password": "strongpass123",
    })

    response = await client.post("/auth/register", json={
        "first_name": "Petr",
        "last_name": "Ivanov",
        "login": unique_login,
        "password": "anotherpass",
    })
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_success(client):
    """Успешный логин"""
    unique_login = f"user_{uuid.uuid4().hex[:8]}"

    await client.post("/auth/register", json={
        "first_name": "Ivan",
        "last_name": "Petrov",
        "login": unique_login,
        "password": "strongpass123",
    })

    response = await client.post(
        "/auth/login",
        data={"username": unique_login, "password": "strongpass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    """Логин с неверным паролем"""
    unique_login = f"user_{uuid.uuid4().hex[:8]}"

    await client.post("/auth/register", json={
        "first_name": "Ivan",
        "last_name": "Petrov",
        "login": unique_login,
        "password": "strongpass123",
    })

    response = await client.post(
        "/auth/login",
        data={"username": unique_login, "password": "wrongpassword"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client):
    """Логин несуществующего пользователя"""
    response = await client.post(
        "/auth/login",
        data={"username": "no_such_user", "password": "anypass"},
    )
    assert response.status_code == 401