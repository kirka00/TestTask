# Тестирование

## Структура тестов

```
tests/
├── __init__.py
├── conftest.py          # Fixtures и конфигурация pytest
├── test_api.py          # Тесты API endpoints
├── test_security.py     # Тесты безопасности (JWT, bcrypt)
└── test_models.py       # Тесты моделей базы данных
```

## Запуск тестов

### Установка зависимостей

Если ещё не установлены:
```bash
pip install -r requirements.txt
```

### Запуск всех тестов

```bash
pytest
```

### Запуск с подробным выводом

```bash
pytest -v
```

### Запуск конкретного файла

```bash
pytest tests/test_api.py
```

### Запуск конкретного теста

```bash
pytest tests/test_api.py::TestUserRegistration::test_register_user_success
```

### Запуск конкретного класса тестов

```bash
pytest tests/test_api.py::TestUserLogin
```

### Запуск с отчетом о покрытии

```bash
pytest --cov=app --cov-report=html
```

### Показать какие тесты будут запущены без их выполнения

```bash
pytest --collect-only
```

## В Docker

### Запуск тестов в контейнере

```bash
docker-compose exec app pytest
```

### Запуск с покрытием в контейнере

```bash
docker-compose exec app pytest --cov=app --cov-report=term-missing
```

## Описание тестов

### test_api.py
- **TestRootEndpoints**: Тесты базовых endpoints (/, /health)
- **TestUserRegistration**: Тесты регистрации пользователей
  - Успешная регистрация
  - Дубликат email
  - Дубликат username
  - Валидация данных
- **TestUserLogin**: Тесты авторизации
  - Успешный вход
  - Неверный пароль
  - Несуществующий пользователь
- **TestCurrentUser**: Тесты получения данных пользователя
  - С валидным токеном
  - Без токена
  - С невалидным токеном
- **TestIntegration**: Интеграционные тесты
  - Полный flow регистрация->вход->получение данных
  - Работа с несколькими пользователями

### test_security.py
- **TestPasswordHashing**: Тесты хеширования паролей
  - Хеширование
  - Проверка правильного пароля
  - Проверка неправильного пароля
  - Уникальность хешей (salt)
- **TestJWTTokens**: Тесты JWT токенов
  - Создание токена
  - Декодирование токена
  - Обработка невалидных токенов
  - Кастомное время истечения

### test_models.py
- **TestUserModel**: Тесты модели User
  - Создание пользователя
  - Уникальность email
  - Уникальность username
  - Запросы к БД
