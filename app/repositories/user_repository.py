# repositories/user_repository.py
from models.user import User


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users_by_id: dict[str, User] = {}

    def get_by_id(self, user_id: str) -> User | None:
        if not isinstance(user_id, str) or not user_id.strip():
            return None
        return self._users_by_id.get(user_id.strip())

    def get_by_username(self, username: str) -> User | None:
        if not isinstance(username, str) or not username.strip():
            return None
        normalized = username.strip().lower()
        for user in self._users_by_id.values():
            if user.username == normalized:
                return user
        return None

    def save_user(self, user: User) -> None:
        if not isinstance(user, User):
            raise ValueError("Expected a User instance.")
        self._users_by_id[user.id] = user

    def delete_by_id(self, user_id: str) -> bool:
        if not isinstance(user_id, str) or not user_id.strip():
            return False
        return self._users_by_id.pop(user_id.strip(), None) is not None

    def list_users(self) -> list[User]:
        return list(self._users_by_id.values())