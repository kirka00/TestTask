import pytest
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
)
from datetime import timedelta


class TestPasswordHashing:
    """Тесты хеширования паролей"""

    def test_hash_password(self):
        password = "mypassword123"
        hashed = get_password_hash(password)
        assert hashed != password
        assert len(hashed) > 0
        assert hashed.startswith("$2b$")  # bcrypt prefix

    def test_verify_correct_password(self):
        """Проверка правильного пароля"""
        password = "mypassword123"
        hashed = get_password_hash(password)
        assert verify_password(password, hashed) is True

    def test_verify_wrong_password(self):
        """Проверка неправильного пароля"""
        password = "mypassword123"
        wrong_password = "wrongpassword"
        hashed = get_password_hash(password)
        assert verify_password(wrong_password, hashed) is False

    def test_different_hashes_for_same_password(self):
        """Каждый раз генерируется разный хеш для одного пароля"""
        password = "mypassword123"
        hash1 = get_password_hash(password)
        hash2 = get_password_hash(password)
        assert hash1 != hash2
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestJWTTokens:
    """Тесты JWT токенов"""

    def test_create_access_token(self):
        """Создание access token"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        assert token is not None
        assert len(token) > 0
        assert isinstance(token, str)

    def test_decode_valid_token(self):
        """Декодирование валидного токена"""
        email = "test@example.com"
        data = {"sub": email}
        token = create_access_token(data)
        decoded_email = decode_access_token(token)
        assert decoded_email == email

    def test_decode_invalid_token(self):
        """Декодирование невалидного токена"""
        invalid_token = "invalid.token.here"
        result = decode_access_token(invalid_token)
        assert result is None

    def test_token_with_custom_expiration(self):
        """Создание токена с пользовательским временем истечения"""
        data = {"sub": "test@example.com"}
        expires_delta = timedelta(minutes=60)
        token = create_access_token(data, expires_delta)
        assert token is not None
        decoded_email = decode_access_token(token)
        assert decoded_email == "test@example.com"

    def test_token_structure(self):
        """Проверка структуры JWT токена"""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        # JWT токен должен состоять из 3 частей, разделенных точками
        parts = token.split(".")
        assert len(parts) == 3
