# Тестовое задание FastAPI

Бэкенд-приложение на FastAPI с функциональностью регистрации, авторизации и получения данных текущего пользователя.

## Технологический стек

- **Python 3.12+**
- **FastAPI** - фреймворк для создания API
- **SQLAlchemy** - ORM для работы с базой данных
- **Pydantic** - валидация данных и настройки
- **PostgreSQL** - реляционная база данных
- **Docker** - контейнеризация приложения
- **JWT** - аутентификация через JSON Web Tokens
- **Bcrypt** - хеширование паролей

## Функциональность

### API Endpoints

1. **POST /api/register** - Регистрация нового пользователя
   - Принимает: email, username, password
   - Возвращает: данные созданного пользователя

2. **POST /api/login** - Авторизация пользователя
   - Принимает: email, password
   - Возвращает: JWT access token

3. **GET /api/users/me** - Получение данных текущего пользователя
   - Требует: Authorization header с JWT token
   - Возвращает: данные аутентифицированного пользователя

- **GET /** - Приветственное сообщение

## Структура проекта

```
.
├── app/
│   ├── __init__.py
│   ├── main.py              # Главный файл приложения
│   ├── api/
│   │   ├── __init__.py
│   │   └── auth.py          # Маршруты аутентификации
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py        # Конфигурация приложения
│   │   ├── database.py      # Настройка базы данных
│   │   └── security.py      # Функции безопасности (JWT, хеширование)
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py          # Модель пользователя
│   └── schemas/
│       ├── __init__.py
│       └── user.py          # Pydantic схемы
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── TESTING.md
└── README.md
```

## Установка и запуск

### Предварительные требования

- Docker и Docker Compose
- Git (для клонирования репозитория)

### Шаги по запуску

1. **Клонируйте репозиторий** (если применимо):
   ```bash
   git clone <repository-url>
   cd test_task
   ```

2. **Создайте файл .env**:
   ```bash
   cp .env.example .env
   ```
   
   Отредактируйте `.env` при необходимости:
   ```env
   DATABASE_URL=postgresql://postgres:postgres@db:5432/fastapi_auth
   SECRET_KEY=your-very-secret-key-here
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   PROJECT_NAME=FastAPI Auth API
   ```

3. **Запустите приложение с помощью Docker Compose**:
   ```bash
   docker-compose up --build -d
   ```

   Приложение будет доступно по адресу: `http://localhost:8000`

4. **Доступ к интерактивной документации API**:
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`

### Остановка приложения

```bash
docker-compose down
```

Для удаления данных базы данных:
```bash
docker-compose down -v
```

## Примеры использования API

### 1. Регистрация пользователя

```bash
curl -X POST "http://localhost:8000/api/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "securepassword123"
  }'
```

### 2. Авторизация

```bash
curl -X POST "http://localhost:8000/api/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword123"
  }'
```

Ответ:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Получение данных текущего пользователя

```bash
curl -X GET "http://localhost:8000/api/users/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Тестирование

Проект включает полный набор автоматических тестов с использованием pytest.

### Запуск тестов

```bash
# Запуск всех тестов
pytest

# С отчетом о покрытии
pytest --cov=app --cov-report=term-missing

# В Docker контейнере
docker-compose exec app pytest
```

### Типы тестов

- **API тесты** (`test_api.py`): Тестирование всех endpoints
- **Тесты безопасности** (`test_security.py`): JWT, bcrypt
- **Тесты моделей** (`test_models.py`): Работа с БД

Подробнее см. [TESTING.md](TESTING.md)

## Разработка

### Локальная разработка без Docker

1. Создайте виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/bin/activate  # для Windows: venv\Scripts\activate
   ```

2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

3. Запустите PostgreSQL локально или измените `DATABASE_URL` в `.env`

4. Запустите приложение:
   ```bash
   uvicorn app.main:app --reload
   ```

## База данных

Приложение использует PostgreSQL. Таблицы создаются автоматически при запуске приложения с помощью SQLAlchemy.

### Модель User

- `id` - уникальный идентификатор
- `email` - email пользователя (уникальный)
- `username` - имя пользователя (уникальное)
- `hashed_password` - хешированный пароль
- `is_active` - статус активности
- `created_at` - дата создания
- `updated_at` - дата последнего обновления

