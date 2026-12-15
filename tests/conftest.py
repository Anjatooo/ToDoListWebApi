import pytest
import asyncio
import os
import uuid
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from dotenv import load_dotenv

from src.main import app
from src.presentation.dependencies import get_uow
from src.infrastructure.data_base.unit_of_work import SqlAlchemyUnitOfWork

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


@pytest.fixture(scope="session")
def event_loop():
    """Создаём event loop на всю сессию тестов"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def test_session_factory():
    """Создаём тестовый session_factory"""
    engine = create_async_engine(DATABASE_URL)
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    yield factory
    await engine.dispose()


@pytest.fixture
def override_uow(test_session_factory):
    """Переопределяем get_uow на тестовый SqlAlchemyUnitOfWork"""

    async def _get_test_uow():
        async with SqlAlchemyUnitOfWork(test_session_factory) as uow:
            yield uow

    app.dependency_overrides[get_uow] = _get_test_uow
    yield
    app.dependency_overrides.clear()


@pytest.fixture
async def client(override_uow):
    """Тестовый HTTP-клиент"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def auth_headers(client):
    """Регистрируем пользователя, логинимся и возвращаем заголовки с токеном"""
    unique_login = f"testuser_{uuid.uuid4().hex[:8]}"

    # Регистрация
    await client.post(
        "/auth/register",
        json={
            "first_name": "Test",
            "last_name": "User",
            "login": unique_login,
            "password": "testpass123",
        },
    )

    # Логин (OAuth2PasswordRequestForm принимает form-data)
    login_response = await client.post(
        "/auth/login",
        data={"username": unique_login, "password": "testpass123"},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


@pytest.fixture
async def test_category(client, auth_headers):
    """Создаём тестовую категорию и возвращаем её id"""
    response = await client.post(
        "/categories/",
        json={"name": f"TestCategory_{uuid.uuid4().hex[:6]}"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    return response.json()
