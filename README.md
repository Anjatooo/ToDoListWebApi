# ToDoList Web API

REST API для управления задачами на **FastAPI** с базой данных **PostgreSQL** и кэшем **Redis**. Проект построен по принципам **Clean Architecture** и **Domain-Driven Design**.

---

## Содержание

- [Описание](#описание)
- [Технологии](#технологии)
- [Архитектура](#архитектура)
- [Структура проекта](#структура-проекта)
- [Требования](#требования)
- [Установка и запуск](#установка-и-запуск)
- [Переменные окружения](#переменные-окружения)
- [API документация](#api-документация)
- [База данных](#база-данных)
- [Тестирование](#тестирование)
- [Docker](#docker)

---

## Описание

Проект реализует бэкенд для системы управления задачами (To-Do List) со следующими возможностями:

- Регистрация и авторизация пользователей через JWT токены
- Создание, редактирование и удаление задач и категорий
- Отметка выполнения задач (смена статуса)
- Фильтрация задач по статусу и категории
- Сортировка задач по приоритету и сроку выполнения
- Пагинация списка задач
- Смена пароля и обновление токена без повторной авторизации
- Кэширование списка задач через Redis

---

## Технологии

| Технология | Назначение |
|-----------|-----------|
| **Python 3.12** | Язык программирования |
| **FastAPI** | Веб-фреймворк для создания асинхронных REST API |
| **SQLAlchemy 2.0** | ORM для работы с базой данных (async) |
| **Alembic** | Миграции базы данных |
| **PostgreSQL 15** | Реляционная база данных |
| **Redis 7** | Кэширование и pub/sub |
| **Pydantic v2** | Валидация входных и выходных данных |
| **Pytest + httpx** | Unit и E2E тестирование |
| **python-jose** | JWT токены (access + refresh) |
| **passlib + bcrypt** | Хеширование паролей |
| **Docker Compose** | Контейнеризация и оркестрация |
| **Uvicorn** | ASGI сервер для запуска FastAPI |

---

## Архитектура

Проект построен по принципам **Clean Architecture** с разделением на четыре слоя:

```
┌─────────────────────────────────────────────────────────┐
│  Presentation Layer (API)                               │
│  - FastAPI роутеры (src/presentation/api/)              │
│  - Pydantic схемы для валидации (src/presentation/schemas/) │
│  - Зависимости / Dependency Injection                   │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  Application Layer (Use Cases)                          │
│  - Интерфейсы репозиториев (Protocol)                   │
│  - Unit of Work паттерн                                 │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  Domain Layer (Entities)                                │
│  - Доменные сущности: User, Task, Category              │
│  - Бизнес-правила и валидация                           │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  Infrastructure Layer (Data Access)                     │
│  - SQLAlchemy модели                                    │
│  - Реализация репозиториев                              │
│  - Миграции Alembic                                     │
│  - Redis кэш                                            │
└─────────────────────────────────────────────────────────┘
```

### Ключевые паттерны

- **Unit of Work** — управление транзакциями и сессиями БД
- **Repository** — абстракция доступа к данным
- **Dependency Injection** — внедрение зависимостей через FastAPI
- **DTO** — передача данных между слоями через Pydantic схемы

---

## Структура проекта

```
ToDoListWebApi/
├── alembic/                    # Миграции базы данных
│   ├── versions/              # Файлы миграций
│   └── env.py                 # Конфигурация Alembic
├── examples/                   # E2E тесты
│   └── test_e2e.py            # Сквозной тест
├── src/
│   ├── application/           # Слой приложения
│   │   └── interfaces/        # Интерфейсы (Protocol)
│   │       ├── repository.py  # Абстракции репозиториев
│   │       └── unit_of_work.py # Интерфейс UoW
│   ├── entities/              # Доменные сущности
│   │   ├── abstract/          # Базовые классы
│   │   ├── category.py        # Сущность Category
│   │   ├── task.py            # Сущность Task
│   │   ├── user.py            # Сущность User
│   │   └── strategy/          # Стратегии валидации
│   │       └── strategies.py
│   ├── infrastructure/        # Инфраструктурный слой
│   │   ├── cache/             # Кэширование
│   │   │   └── redis_cache.py # Redis клиент
│   │   └── data_base/         # Работа с БД
│   │       ├── data_base.py   # Конфигурация подключения к БД
│   │       ├── models.py      # SQLAlchemy модели
│   │       ├── repositories/  # Реализации репозиториев
│   │       └── unit_of_work.py # SqlAlchemyUnitOfWork
│   ├── presentation/          # Слой представления
│   │   ├── api/               # FastAPI роутеры
│   │   │   ├── auth.py        # Эндпоинты авторизации
│   │   │   ├── categories.py  # Эндпоинты категорий
│   │   │   └── tasks.py       # Эндпоинты задач
│   │   ├── core/              # Ядро presentation
│   │   │   └── security.py    # JWT, хеширование паролей
│   │   ├── dependencies.py    # FastAPI зависимости
│   │   └── schemas/           # Pydantic схемы
│   │       ├── auth.py
│   │       ├── category.py
│   │       |── task.py
│   │       └── user.py
│   └── main.py                # Точка входа приложения
├── tests/                      # Unit тесты
│   ├── conftest.py            # Фикстуры pytest
│   ├── test_auth.py           # Тесты авторизации
│   ├── test_cache.py          # Тесты кэширования
│   ├── test_categories.py     # Тесты категорий
│   └── test_tasks.py          # Тесты задач
├── .env.example               # Пример переменных окружения
├── .gitignore                 # Игнорируемые файлы
├── alembic.ini                # Конфигурация Alembic
├── docker-compose.yml         # Docker Compose конфигурация
├── Dockerfile                 # Docker образ приложения
├── entrypoint.sh              # Скрипт запуска контейнера
├── pytest.ini                 # Конфигурация pytest
├── README.md                  # Документация проекта
└── requirements.txt           # Зависимости Python
```

---

## Требования

- Python 3.12 или выше
- Docker и Docker Compose
- Git

---

## Установка и запуск

### 1. Клонирование репозитория

```bash
git clone https://github.com/Anjatooo/ToDoListWebApi.git
cd ToDoListWebApi
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
DATABASE_URL=postgresql+asyncpg://postgres:admin@postgres:5432/postgres
SECRET_KEY=your-secret-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDIS_URL=redis://redis:6379/0
```

> **Важно:** файл `.env` уже добавлен в `.gitignore` и не попадает в репозиторий.

### 3. Запуск через Docker Compose

```bash
docker-compose up --build
```

При первом запуске:
- Будут созданы контейнеры PostgreSQL, Redis и приложения
- Alembic автоматически применит миграции и создаст таблицы
- Приложение станет доступно на порту `8000`

### 4. Проверка работы

Откройте браузер и перейдите по адресу:

- **Swagger UI** (интерактивная документация): http://localhost:8000/docs
- **ReDoc** (альтернативная документация): http://localhost:8000/redoc
- **Корневой эндпоинт**: http://localhost:8000/

### 5. Остановка приложения

```bash
docker-compose down
```

Для удаления volumes (базы данных):

```bash
docker-compose down -v
```

---

## Переменные окружения

| Переменная | Описание | Пример | Обязательна |
|-----------|---------|--------|-------------|
| `DATABASE_URL` | URL подключения к PostgreSQL | `postgresql+asyncpg://postgres:admin@postgres:5432/postgres` | Да |
| `SECRET_KEY` | Секретный ключ для JWT токенов | `your-secret-key-here` | Да |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Время жизни access токена в минутах | `30` | Нет (по умолчанию 30) |
| `REDIS_URL` | URL подключения к Redis | `redis://redis:6379/0` | Нет (по умолчанию `redis://redis:6379/0`) |

---

## API документация

### Авторизация и аутентификация

#### Выход из системы

```http
POST /auth/logout
```
Ответ: 200 OK

#### Регистрация пользователя

```http
POST /auth/register
Content-Type: application/json

{
  "first_name": "Иван",
  "last_name": "Петров",
  "login": "ivan_petrov",
  "password": "secure_password123"
}
```

**Ответ:** `201 Created`

#### Авторизация (получение токенов)

```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=ivan_petrov&password=secure_password123
```

**Ответ:** `200 OK`

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Обновление токена

```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Ответ:** `200 OK` с новыми токенами

#### Смена пароля

```http
POST /auth/change-password
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "old_password": "secure_password123",
  "new_password": "new_secure_password456"
}
```

**Ответ:** `200 OK`

```json
{
  "message": "Пароль успешно изменён"
}
```

---

### Категории

Все эндпоинты категорий требуют авторизации через заголовок:

```http
Authorization: Bearer <access_token>
```

#### Создание категории

```http
POST /categories/
Content-Type: application/json

{
  "name": "Работа"
}
```

**Ответ:** `201 Created`

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "Работа"
}
```

#### Получение списка категорий

```http
GET /categories/
```

**Ответ:** `200 OK`

```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "Работа"
  },
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "name": "Личное"
  }
]
```

#### Получение категории по ID

```http
GET /categories/{category_id}
```

**Ответ:** `200 OK` или `404 Not Found`

#### Обновление категории

```http
PUT /categories/{category_id}
Content-Type: application/json

{
  "name": "Работа (обновлено)"
}
```

**Ответ:** `200 OK`

#### Удаление категории

```http
DELETE /categories/{category_id}
```

**Ответ:** `204 No Content`

---

### Задачи

Все эндпоинты задач требуют авторизации.

#### Создание задачи

```http
POST /tasks/
Content-Type: application/json

{
  "name": "Завершить проект",
  "description": "Закончить разработку API",
  "id_category": "550e8400-e29b-41d4-a716-446655440000",
  "priority": 2,
  "due_date": "2024-12-31T23:59:59"
}
```

**Параметры:**
- `name` (string, обязательный) — название задачи (1–100 символов)
- `description` (string, опциональный) — описание (до 200 символов)
- `id_category` (UUID, обязательный) — ID категории
- `priority` (int, опциональный) — приоритет: `0` (низкий), `1` (средний), `2` (высокий). По умолчанию `0`
- `due_date` (datetime, опциональный) — срок выполнения

**Ответ:** `201 Created`

```json
{
  "id": "770e8400-e29b-41d4-a716-446655440002",
  "name": "Завершить проект",
  "description": "Закончить разработку API",
  "uuid_category": "550e8400-e29b-41d4-a716-446655440000",
  "uuid_user": "880e8400-e29b-41d4-a716-446655440003",
  "status": 0,
  "priority": 2,
  "due_date": "2024-12-31T23:59:59"
}
```

#### Получение списка задач

```http
GET /tasks/?skip=0&limit=10&status=0&category_id=550e8400-e29b-41d4-a716-446655440000&sort_by=priority
```

**Параметры запроса:**
- `skip` (int) — количество пропущенных задач для пагинации (по умолчанию `0`)
- `limit` (int) — максимальное количество задач (`1–100`, по умолчанию `10`)
- `status` (int) — фильтр по статусу: `0` (не выполнено), `1` (выполнено)
- `category_id` (UUID) — фильтр по категории
- `sort_by` (string) — сортировка: `priority` (по убыванию приоритета) или `due_date` (по возрастанию срока). По умолчанию `priority`

**Ответ:** `200 OK`

```json
[
  {
    "id": "770e8400-e29b-41d4-a716-446655440002",
    "name": "Завершить проект",
    "description": "Закончить разработку API",
    "uuid_category": "550e8400-e29b-41d4-a716-446655440000",
    "uuid_user": "880e8400-e29b-41d4-a716-446655440003",
    "status": 0,
    "priority": 2,
    "due_date": "2024-12-31T23:59:59"
  }
]
```

#### Получение задачи по ID

```http
GET /tasks/{task_id}
```

**Ответ:** `200 OK` или `404 Not Found`

#### Обновление задачи

```http
PUT /tasks/{task_id}
Content-Type: application/json

{
  "name": "Завершить проект (обновлено)",
  "description": "Закончить разработку и деплой",
  "id_category": "550e8400-e29b-41d4-a716-446655440000",
  "priority": 1,
  "due_date": "2024-12-25T23:59:59"
}
```

**Ответ:** `200 OK`

#### Изменение статуса задачи

```http
PATCH /tasks/{task_id}/status?new_status=1
```

**Параметры:**
- `new_status` (int, обязательный) — новый статус: `0` (не выполнено), `1` (выполнено)

**Ответ:** `200 OK`

#### Удаление задачи

```http
DELETE /tasks/{task_id}
```

**Ответ:** `204 No Content`

---

### Коды ответов

| Код | Описание |
|-----|---------|
| `200` | Успешное выполнение запроса |
| `201` | Ресурс успешно создан |
| `204` | Ресурс успешно удалён (без тела ответа) |
| `400` | Неверный запрос (ошибка валидации) |
| `401` | Не авторизован (отсутствует или невалидный токен) |
| `404` | Ресурс не найден |
| `422` | Ошибка валидации данных (Pydantic) |
| `500` | Внутренняя ошибка сервера |

---

## База данных

### Схема базы данных

```
┌─────────────────────┐
│   user_account      │
├─────────────────────┤
│ id (UUID, PK)       │
│ first_name (String) │
│ last_name (String)  │
│ login (String, UQ)  │
│ password_hash       │
└─────────────────────┘
         │
         │ 1:N
         │
    ┌────┴────┐
    │         │
    │         │
┌───┴───┐ ┌──┴──────┐
│category│ │  task   │
├────────┤ ├─────────┤
│id (PK) │ │id (PK)  │
│id_user │ │id_user  │
│name    │ │id_cat   │
└────────┘ │name     │
     │     │desc     │
     │     │status   │
     │ 1:N │priority │
     │     │due_date │
     └─────┤         │
           └─────────┘
```

### Таблицы

#### user_account

Хранит информацию о пользователях системы.

| Колонка | Тип | Описание |
|---------|-----|---------|
| `id` | UUID | Первичный ключ |
| `first_name` | String(100) | Имя пользователя |
| `last_name` | String(100) | Фамилия пользователя |
| `login` | String(50) | Уникальный логин (индексирован) |
| `password_hash` | String(255) | Хешированный пароль (bcrypt) |

#### category

Категории для группировки задач.

| Колонка | Тип | Описание |
|---------|-----|---------|
| `id` | UUID | Первичный ключ |
| `id_user` | UUID | Внешний ключ на `user_account` |
| `name` | String(100) | Название категории |

#### task

Задачи пользователей.

| Колонка | Тип | Описание |
|---------|-----|---------|
| `id` | UUID | Первичный ключ |
| `id_category` | UUID | Внешний ключ на `category` |
| `id_user` | UUID | Внешний ключ на `user_account` |
| `name` | String(100) | Название задачи |
| `description` | String(200) | Описание задачи (nullable) |
| `status` | Integer | Статус: `0` (не выполнено), `1` (выполнено) |
| `priority` | Integer | Приоритет: `0` (низкий), `1` (средний), `2` (высокий) |
| `due_date` | DateTime | Срок выполнения (nullable) |

### Миграции

Миграции управляются через Alembic. При первом запуске приложения миграции применяются автоматически через `entrypoint.sh`.

**Создание новой миграции:**

```bash
docker-compose exec app alembic revision --autogenerate -m "description"
```

**Применение миграций:**

```bash
docker-compose exec app alembic upgrade head
```

**Откат миграций:**

```bash
docker-compose exec app alembic downgrade -1
```

### Нормализация базы данных (3НФ)

Модель данных приведена к **третьей нормальной форме**:

- **1НФ** — все поля содержат атомарные значения (нет массивов и списков в ячейках)
- **2НФ** — все неключевые поля полностью функционально зависят от первичного ключа
- **3НФ** — нет транзитивных зависимостей между неключевыми полями

#### Обоснование денормализации

Поле `id_user` в таблице `task` формально создаёт транзитивную зависимость (`task → category → user`), что нарушает строгую 3НФ. Однако это решение принято **осознанно** по следующим причинам:

1. **Производительность** — фильтрация задач пользователя выполняется без `JOIN` через таблицу `category`, что критично при пагинации и фильтрации больших объёмов данных
2. **Упрощение запросов** — прямой доступ к `task.id_user` упрощает SQL-запросы и снижает сложность ORM-маппинга
3. **Целостность данных** — при удалении категории задачи пользователя сохраняются и остаются доступными для просмотра
4. **Требования ТЗ** — прямая связь task-user соответствует бизнес-логике системы управления задачами

Денормализация обоснована требованиями к производительности и не нарушает бизнес-целостность данных, так как `id_user` в `task` всегда синхронизирован с `id_user` в `category` на уровне приложения.

### Защита от SQL-инъекций

Все запросы к базе данных выполняются через **SQLAlchemy ORM** с использованием параметризованных запросов. Пользовательский ввод никогда не конкатенируется напрямую в SQL-строки, что полностью исключает возможность SQL-инъекций.

**Пример безопасного запроса:**

```python
# Безопасно — SQLAlchemy автоматически параметризует запрос
stmt = select(TaskBase).where(TaskBase.id_user == user_id)
```

---

## Тестирование

### Запуск тестов

```bash
docker-compose exec app pytest -v
```

### Покрытие тестами

Проект содержит **28 тестов**, покрывающих весь основной функционал:

| Файл | Количество тестов | Что тестирует |
|------|------------------|---------------|
| `tests/test_auth.py` | 7 | Регистрация, авторизация, смена пароля, refresh-токен |
| `tests/test_cache.py` | 1 | Кэширование списка задач через Redis |
| `tests/test_categories.py` | 7 | CRUD операции с категориями, проверка авторизации |
| `tests/test_tasks.py` | 12 | CRUD операций с задачами, фильтрация, пагинация, сортировка, смена статуса |
| `examples/test_e2e.py` | 1 | Сквозной тест полного пользовательского сценария |

### Типы тестов

**Unit-тесты** (`tests/`):
- Тестируют отдельные эндпоинты изолированно
- Используют фикстуры для создания тестовых данных
- Проверяют валидацию, бизнес-логику, работу с БД

**E2E-тест** (`examples/test_e2e.py`):
- Проходит полный пользовательский сценарий
- Регистрация → Авторизация → Создание категории → Создание задачи → Изменение статуса → Удаление
- Тестирует интеграцию всех компонентов системы

### Примеры тестовых сценариев

- Регистрация нового пользователя
- Попытка регистрации с существующим логином
- Авторизация с правильными и неправильными credentials
- Создание задачи с валидными и невалидными данными
- Фильтрация задач по статусу и категории
- Пагинация списка задач
- Смена статуса задачи
- Сортировка задач по приоритету
- Попытка доступа без авторизации
- Кэширование и инвалидация кэша задач

---

## Docker

### Контейнеры

Проект разворачивается через Docker Compose и включает три сервиса:

| Сервис | Образ | Порт | Описание |
|--------|-------|------|----------|
| `todo_postgres` | `postgres:15-alpine` | 5432 | База данных PostgreSQL |
| `todo_redis` | `redis:7-alpine` | 6379 | Кэш и pub/sub |
| `todo_app` | `todolistwebapi-app` | 8000 | FastAPI приложение |

### Dockerfile

Приложение собирается в легковесный образ на основе `python:3.12-slim`:

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Установка зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование кода
COPY . .

# Скрипт запуска
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
```
### dockerignore

Файл исключает ненужные файлы из контекста сборки Docker (ускоряет сборку и уменьшает размер образа):

__pycache__/
*.pyc
*.pyo
.pytest_cache/
.venv/
.env
*.egg-info/
.git/
.gitignore
README.md
test_results.txt

### entrypoint.sh

Скрипт запуска выполняет следующие действия:

1. Ожидает готовности PostgreSQL (healthcheck через `nc`)
2. Применяет миграции Alembic
3. Запускает Uvicorn-сервер

```bash
#!/bin/sh
echo "Waiting for database..."
while ! nc -z postgres 5432; do
    sleep 0.1
done
echo "Database started"

echo "Running migrations..."
alembic upgrade head

echo "Starting application..."
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### Volumes

Docker Compose использует volumes для сохранения данных:

- `postgres_data` — данные PostgreSQL (сохраняются между перезапусками)
- `redis_data` — данные Redis

---

