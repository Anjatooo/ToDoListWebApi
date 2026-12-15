```markdown
# ToDoList Web API

REST API для управления задачами на FastAPI с PostgreSQL и Redis.

## 📋 Описание

Проект реализует систему управления задачами (To-Do List) с авторизацией через JWT.
Архитектура построена по принципам **Clean Architecture** и **DDD** (Domain-Driven Design).

## 🏗 Архитектура

```
src/
├── entities/              # Доменные сущности (User, Task, Category)
├── application/           # Интерфейсы и Use Cases (UnitOfWork, Repositories)
├── infrastructure/        # Реализация работы с БД (SQLAlchemy, Alembic)
└── presentation/          # API слой (FastAPI роутеры, Pydantic-схемы)
```

## 🚀 Быстрый старт

### Требования
- Python 3.12+
- Docker Desktop
- Git

### 1. Клонировать репозиторий
```bash
git clone https://github.com/Anjatooo/ToDoListWebApi.git
cd ToDoListWebApi
```

### 2. Создать `.env`
```env
DATABASE_URL=postgresql+asyncpg://postgres:admin@postgres:5432/postgres
SECRET_KEY=your-secret-key-here
```

### 3. Запустить через Docker Compose
```bash
docker-compose up --build
```

### 4. Открыть документацию API
👉 http://localhost:8000/docs

## 🧪 Тестирование

```bash
docker-compose exec app pytest -v
```

Покрытие: 24 теста (auth, categories, tasks).

## 📦 Технологии

| Технология | Версия | Назначение |
|-----------|--------|-----------|
| FastAPI | 0.104 | REST API |
| SQLAlchemy | 2.0 (async) | ORM |
| Alembic | 1.13 | Миграции БД |
| PostgreSQL | 15 | Основная БД |
| Redis | 7 | Кэш |
| python-jose | 3.3 | JWT токены |
| passlib | 1.7 | Хеширование паролей |
| Docker | latest | Контейнеризация |
| Pytest | 7.4 | Тестирование |

## 🔐 Авторизация

Используется **OAuth2 Password Flow** с JWT токенами:

1. `POST /auth/register` — регистрация
2. `POST /auth/login` — получение access + refresh токенов
3. `POST /auth/refresh` — обновление токена
4. `POST /auth/change-password` — смена пароля
5. В Swagger нажать **Authorize** → ввести логин/пароль

## 📊 Эндпоинты

### Auth
| Метод | Путь | Описание |
|-------|------|---------|
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Логин (получение токенов) |
| POST | `/auth/refresh` | Обновление токена |
| POST | `/auth/change-password` | Смена пароля |

### Categories (нужна авторизация)
| Метод | Путь | Описание |
|-------|------|---------|
| POST | `/categories/` | Создать категорию |
| GET | `/categories/` | Список категорий |
| GET | `/categories/{id}` | Получить категорию |
| PUT | `/categories/{id}` | Обновить категорию |
| DELETE | `/categories/{id}` | Удалить категорию |

### Tasks (нужна авторизация)
| Метод | Путь | Описание |
|-------|------|---------|
| POST | `/tasks/` | Создать задачу |
| GET | `/tasks/` | Список задач (с пагинацией и фильтрами) |
| GET | `/tasks/{id}` | Получить задачу |
| PUT | `/tasks/{id}` | Обновить задачу |
| PATCH | `/tasks/{id}/status` | Сменить статус |
| DELETE | `/tasks/{id}` | Удалить задачу |

### Параметры фильтрации задач
- `skip` — количество пропущенных задач (пагинация)
- `limit` — максимум задач (1-100)
- `status` — фильтр по статусу (0 = не выполнено, 1 = выполнено)
- `category_id` — фильтр по категории

## 🗄 База данных

Таблицы создаются автоматически через Alembic при старте контейнера:
- `user_account` — пользователи
- `category` — категории (FK на user_account)
- `task` — задачи (FK на category и user_account)

## 🗂 Нормализация базы данных

Модель данных приведена к **3 нормальной форме (3НФ)**:

- **1НФ**: Все поля атомарны (нет массивов, списков)
- **2НФ**: Все неключевые поля зависят от всего первичного ключа
- **3НФ**: Нет транзитивных зависимостей

**Обоснование денормализации**: Поле `id_user` в таблице `task` дублирует связь через `category.id_user`. Это сделано сознательно для:
- Ускорения фильтрации задач пользователя без JOIN через category
- Упрощения запросов при пагинации и фильтрации
- Соответствия требованиям ТЗ (прямая связь task-user)

Такая денормализация обоснована производительностью и не нарушает целостность данных.

## 📝 Лицензия

MIT
```

---



