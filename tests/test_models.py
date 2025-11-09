import pytest
from app.models.user import User
from app.core.security import get_password_hash


class TestUserModel:
    """Тесты модели User"""

    def test_create_user(self, db):
        """Создание пользователя в БД"""
        user = User(
            email="test@example.com",
            username="testuser",
            hashed_password=get_password_hash("password123"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        assert user.id is not None
        assert user.email == "test@example.com"
        assert user.username == "testuser"
        assert user.is_active is True
        assert user.created_at is not None

    def test_user_unique_email(self, db):
        """Email должен быть уникальным"""
        user1 = User(
            email="test@example.com",
            username="user1",
            hashed_password=get_password_hash("password1"),
        )
        user2 = User(
            email="test@example.com",
            username="user2",
            hashed_password=get_password_hash("password2"),
        )
        db.add(user1)
        db.commit()
        db.add(user2)
        with pytest.raises(Exception):  # Должна быть ошибка уникальности
            db.commit()

    def test_user_unique_username(self, db):
        """Username должен быть уникальным"""
        user1 = User(
            email="test1@example.com",
            username="testuser",
            hashed_password=get_password_hash("password1"),
        )
        user2 = User(
            email="test2@example.com",
            username="testuser",
            hashed_password=get_password_hash("password2"),
        )
        db.add(user1)
        db.commit()
        db.add(user2)
        with pytest.raises(Exception):  # Должна быть ошибка уникальности
            db.commit()

    def test_user_query_by_email(self, db):
        """Поиск пользователя по email"""
        user = User(
            email="find@example.com",
            username="finduser",
            hashed_password=get_password_hash("password123"),
        )
        db.add(user)
        db.commit()
        found_user = db.query(User).filter(User.email == "find@example.com").first()
        assert found_user is not None
        assert found_user.username == "finduser"

    def test_user_query_by_username(self, db):
        """Поиск пользователя по username"""
        user = User(
            email="user@example.com",
            username="searchuser",
            hashed_password=get_password_hash("password123"),
        )
        db.add(user)
        db.commit()
        found_user = db.query(User).filter(User.username == "searchuser").first()
        assert found_user is not None
        assert found_user.email == "user@example.com"
