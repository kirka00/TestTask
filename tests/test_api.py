import pytest
from fastapi import status


class TestRootEndpoints:
    """Тесты базовых endpoint'ов"""

    def test_read_root(self, client):
        """Тест корневого endpoint"""
        response = client.get("/")
        assert response.status_code == status.HTTP_200_OK
        assert "message" in response.json()
        assert "FastAPI" in response.json()["message"]


class TestUserRegistration:
    """Тесты регистрации пользователей"""

    def test_register_user_success(self, client, test_user_data):
        """Успешная регистрация нового пользователя"""
        response = client.post("/api/register", json=test_user_data)

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["username"] == test_user_data["username"]
        assert "id" in data
        assert data["is_active"] is True
        assert "created_at" in data
        assert "password" not in data
        assert "hashed_password" not in data

    def test_register_duplicate_email(self, client, test_user_data, registered_user):
        """Попытка регистрации с существующим email"""
        duplicate_user = test_user_data.copy()
        duplicate_user["username"] = "differentuser"
        response = client.post("/api/register", json=duplicate_user)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "already registered" in response.json()["detail"].lower()

    def test_register_duplicate_username(self, client, test_user_data, registered_user):
        """Попытка регистрации с существующим username"""
        duplicate_user = test_user_data.copy()
        duplicate_user["email"] = "different@example.com"
        response = client.post("/api/register", json=duplicate_user)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "already taken" in response.json()["detail"].lower()

    def test_register_invalid_email(self, client, test_user_data):
        """Регистрация с невалидным email"""
        invalid_data = test_user_data.copy()
        invalid_data["email"] = "invalid-email"
        response = client.post("/api/register", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_short_password(self, client, test_user_data):
        """Регистрация с коротким паролем"""
        invalid_data = test_user_data.copy()
        invalid_data["password"] = "12345"  # Меньше 6 символов
        response = client.post("/api/register", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_short_username(self, client, test_user_data):
        """Регистрация с коротким username"""
        invalid_data = test_user_data.copy()
        invalid_data["username"] = "ab"  # Меньше 3 символов
        response = client.post("/api/register", json=invalid_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_missing_fields(self, client):
        """Регистрация без обязательных полей"""
        response = client.post("/api/register", json={})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUserLogin:
    """Тесты авторизации пользователей"""

    def test_login_success(self, client, test_user_data, registered_user):
        """Успешная авторизация"""
        login_data = {
            "email": test_user_data["email"],
            "password": test_user_data["password"],
        }
        response = client.post("/api/login", json=login_data)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert len(data["access_token"]) > 0

    def test_login_wrong_password(self, client, test_user_data, registered_user):
        """Авторизация с неверным паролем"""
        login_data = {"email": test_user_data["email"], "password": "wrongpassword"}
        response = client.post("/api/login", json=login_data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "incorrect" in response.json()["detail"].lower()

    def test_login_nonexistent_user(self, client):
        """Авторизация несуществующего пользователя"""
        login_data = {"email": "nonexistent@example.com", "password": "somepassword"}
        response = client.post("/api/login", json=login_data)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_invalid_email(self, client):
        """Авторизация с невалидным email"""
        login_data = {"email": "invalid-email", "password": "somepassword"}
        response = client.post("/api/login", json=login_data)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_login_missing_fields(self, client):
        """Авторизация без обязательных полей"""
        response = client.post("/api/login", json={})
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestCurrentUser:
    """Тесты получения данных текущего пользователя"""

    def test_get_current_user_success(self, client, test_user_data, auth_token):
        """Успешное получение данных текущего пользователя"""
        headers = {"Authorization": f"Bearer {auth_token}"}
        response = client.get("/api/users/me", headers=headers)
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["username"] == test_user_data["username"]
        assert "id" in data
        assert data["is_active"] is True
        assert "password" not in data
        assert "hashed_password" not in data

    def test_get_current_user_no_token(self, client):
        """Попытка получить данные без токена"""
        response = client.get("/api/users/me")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "not authenticated" in response.json()["detail"].lower()

    def test_get_current_user_invalid_token(self, client):
        """Попытка получить данные с невалидным токеном"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/users/me", headers=headers)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "validate credentials" in response.json()["detail"].lower()

    def test_get_current_user_expired_token(self, client):
        """Попытка получить данные с истекшим токеном"""
        # Используем заведомо истекший токен
        expired_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ0ZXN0QGV4YW1wbGUuY29tIiwiZXhwIjoxfQ.invalid"
        headers = {"Authorization": f"Bearer {expired_token}"}
        response = client.get("/api/users/me", headers=headers)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_current_user_malformed_header(self, client):
        """Попытка получить данные с неправильным заголовком"""
        headers = {"Authorization": "InvalidFormat token"}
        response = client.get("/api/users/me", headers=headers)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestIntegration:
    """Интеграционные тесты"""

    def test_full_user_flow(self, client):
        """Полный цикл: регистрация -> вход -> получение данных"""
        # 1. Регистрация
        user_data = {
            "email": "integration@example.com",
            "username": "integrationuser",
            "password": "integrationpass123",
        }
        register_response = client.post("/api/register", json=user_data)
        assert register_response.status_code == status.HTTP_201_CREATED
        user_id = register_response.json()["id"]
        # 2. Вход
        login_data = {"email": user_data["email"], "password": user_data["password"]}
        login_response = client.post("/api/login", json=login_data)
        assert login_response.status_code == status.HTTP_200_OK
        token = login_response.json()["access_token"]
        # 3. Получение данных пользователя
        headers = {"Authorization": f"Bearer {token}"}
        me_response = client.get("/api/users/me", headers=headers)
        assert me_response.status_code == status.HTTP_200_OK
        user_info = me_response.json()
        # Проверка соответствия данных
        assert user_info["id"] == user_id
        assert user_info["email"] == user_data["email"]
        assert user_info["username"] == user_data["username"]

    def test_multiple_users(self, client):
        """Тест работы с несколькими пользователями"""
        users = [
            {
                "email": f"user{i}@example.com",
                "username": f"user{i}",
                "password": f"password{i}123",
            }
            for i in range(1, 4)
        ]
        tokens = []
        # Регистрация и вход для всех пользователей
        for user_data in users:
            # Регистрация
            register_response = client.post("/api/register", json=user_data)
            assert register_response.status_code == status.HTTP_201_CREATED
            # Вход
            login_data = {
                "email": user_data["email"],
                "password": user_data["password"],
            }
            login_response = client.post("/api/login", json=login_data)
            assert login_response.status_code == status.HTTP_200_OK
            tokens.append(login_response.json()["access_token"])
        # Проверка, что каждый токен возвращает правильного пользователя
        for i, (user_data, token) in enumerate(zip(users, tokens)):
            headers = {"Authorization": f"Bearer {token}"}
            response = client.get("/api/users/me", headers=headers)
            assert response.status_code == status.HTTP_200_OK
            assert response.json()["email"] == user_data["email"]
