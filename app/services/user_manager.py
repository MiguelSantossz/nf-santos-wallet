from app.models.user import User
from app.repositories.user_repository import InMemoryUserRepository


class UserManager:
    def __init__(self, user_repository: InMemoryUserRepository | None = None) -> None:
        self._user_repository = user_repository or InMemoryUserRepository()

    def create_user(
        self,
        name: str,
        username: str,
        password_hash: str,
        user_id: str | None = None,
        is_active: bool = True,
    ) -> User:
        if isinstance(username, str) and username.strip():
            if self._user_repository.get_by_username(username.strip().lower()) is not None:
                raise ValueError(
                    f"Username '{username.strip().lower()}' is already taken."
                )

        if isinstance(user_id, str) and user_id.strip():
            if self._user_repository.get_by_id(user_id.strip()) is not None:
                raise ValueError(f"User with id '{user_id.strip()}' already exists.")

        user = User(
            name=name,
            username=username,
            password_hash=password_hash,
            user_id=user_id,
            is_active=is_active,
        )
        self.add_user(user)
        return user

    def add_user(self, user: User) -> None:
        if not isinstance(user, User):
            raise ValueError("Expected a User instance.")
        self._user_repository.save_user(user)

    def get_by_id(self, user_id: str) -> User | None:
        return self._user_repository.get_by_id(user_id)

    def get_by_username(self, username: str) -> User | None:
        return self._user_repository.get_by_username(username)

    def list_users(self) -> list[User]:
        return self._user_repository.list_users()