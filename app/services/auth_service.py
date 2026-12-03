from dataclasses import dataclass
import hashlib
import hmac
import os
import time
from typing import Callable, Protocol

from models.user import User
from repositories.user_repository import InMemoryUserRepository


class PasswordHasher(Protocol):
    def hash(self, plain_password: str) -> str: ...
    def verify(self, plain_password: str, password_hash: str) -> bool: ...


class PBKDF2PasswordHasher:
    def __init__(self, iterations: int = 100_000) -> None:
        self._iterations = iterations

    def hash(self, plain_password: str) -> str:
        if not isinstance(plain_password, str) or not plain_password:
            raise ValueError("Password must be a non-empty string.")
        salt = os.urandom(16).hex()
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt.encode("utf-8"),
            self._iterations,
        ).hex()
        return f"pbkdf2_sha256${self._iterations}${salt}${digest}"

    def verify(self, plain_password: str, password_hash: str) -> bool:
        if not isinstance(plain_password, str) or not isinstance(password_hash, str):
            return False
        try:
            algorithm, iter_str, salt, expected_digest = password_hash.split("$", 3)
            if algorithm != "pbkdf2_sha256":
                return False
            iterations = int(iter_str)
        except ValueError:
            return False

        actual_digest = hashlib.pbkdf2_hmac(
            "sha256",
            plain_password.encode("utf-8"),
            salt.encode("utf-8"),
            iterations,
        ).hex()
        return hmac.compare_digest(actual_digest, expected_digest)


class AuthError(Exception):
    pass


class InvalidCredentialsError(AuthError):
    pass


class InactiveUserError(AuthError):
    pass


class UserAlreadyExistsError(AuthError):
    pass


class AccountLockedError(AuthError):
    def __init__(self, message: str, retry_after: float) -> None:
        super().__init__(message)
        self.retry_after = retry_after


@dataclass
class _LoginAttemptState:
    failed_attempts: int = 0
    locked_until: float = 0.0


@dataclass(frozen=True)
class AuthSession:
    user_id: str
    username: str


class AuthService:
    MAX_FAILED_ATTEMPTS = 5
    LOCKOUT_SECONDS = 10.0

    def __init__(
        self,
        user_repository: InMemoryUserRepository,
        password_hasher: PasswordHasher | None = None,
        clock: Callable[[], float] | None = None,
        on_account_deleted: Callable[[str], None] | None = None,
    ) -> None:
        self._users = user_repository
        self._hasher = password_hasher or PBKDF2PasswordHasher()
        self._clock = clock or time.monotonic
        self._on_account_deleted = on_account_deleted
        self._attempts_by_user_id: dict[str, _LoginAttemptState] = {}

    @staticmethod
    def _validate_plain_password(plain_password: str) -> None:
        if not isinstance(plain_password, str) or len(plain_password) < 8:
            raise ValueError("Password must be at least 8 characters long.")

    def _get_attempt_state(self, user_id: str) -> _LoginAttemptState:
        return self._attempts_by_user_id.setdefault(user_id, _LoginAttemptState())

    def _clear_attempt_state(self, user_id: str) -> None:
        self._attempts_by_user_id.pop(user_id, None)

    def register(
        self,
        name: str,
        username: str,
        plain_password: str,
        user_id: str | None = None,
    ) -> AuthSession:
        self._validate_plain_password(plain_password)

        if isinstance(username, str) and username.strip():
            if self._users.get_by_username(username.strip().lower()) is not None:
                raise UserAlreadyExistsError(
                    f"Username '{username.strip().lower()}' is already taken."
                )

        if isinstance(user_id, str) and user_id.strip():
            if self._users.get_by_id(user_id.strip()) is not None:
                raise UserAlreadyExistsError(
                    f"User with id '{user_id.strip()}' already exists."
                )

        password_hash = self._hasher.hash(plain_password)
        user = User(
            name=name,
            username=username,
            password_hash=password_hash,
            is_active=True,
            user_id=user_id,
        )
        self._users.save_user(user)
        return AuthSession(user_id=user.id, username=user.username)

    def login(self, username: str, plain_password: str) -> AuthSession:
        if not isinstance(username, str) or not username.strip():
            raise InvalidCredentialsError("Invalid username or password.")
        if not isinstance(plain_password, str) or not plain_password:
            raise InvalidCredentialsError("Invalid username or password.")

        user = self._users.get_by_username(username)
        if user is None:
            raise InvalidCredentialsError("Invalid username or password.")

        now = self._clock()
        state = self._get_attempt_state(user.id)

        if state.locked_until > now:
            remaining = round(state.locked_until - now, 1)
            raise AccountLockedError(
                f"Account temporarily locked due to failed login attempts. "
                f"Try again in {remaining}s.",
                retry_after=remaining,
            )

        if state.locked_until > 0.0 and state.locked_until <= now:
            state.failed_attempts = 0
            state.locked_until = 0.0

        if not self._hasher.verify(plain_password, user.password_hash):
            state.failed_attempts += 1
            if state.failed_attempts >= self.MAX_FAILED_ATTEMPTS:
                state.locked_until = now + self.LOCKOUT_SECONDS
                raise AccountLockedError(
                    f"Too many failed login attempts. "
                    f"Account locked for {int(self.LOCKOUT_SECONDS)} seconds.",
                    retry_after=self.LOCKOUT_SECONDS,
                )
            raise InvalidCredentialsError("Invalid username or password.")

        self._clear_attempt_state(user.id)

        if not user.is_active:
            raise InactiveUserError("User account is inactive.")

        return AuthSession(user_id=user.id, username=user.username)

    def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str,
    ) -> None:
        user = self._get_existing_user(user_id)
        if not isinstance(current_password, str) or not self._hasher.verify(
            current_password, user.password_hash
        ):
            raise InvalidCredentialsError("Current password is incorrect.")

        self._validate_plain_password(new_password)
        if self._hasher.verify(new_password, user.password_hash):
            raise ValueError("New password must be different from the current password.")

        user.password_hash = user._validate_password_hash(
            self._hasher.hash(new_password)
        )
        self._users.save_user(user)

    def change_username(self, user_id: str, new_username: str) -> str:
        user = self._get_existing_user(user_id)
        validated = user._validate_username(new_username)

        if validated == user.username:
            raise ValueError("New username must be different from the current username.")

        existing = self._users.get_by_username(validated)
        if existing is not None and existing.id != user.id:
            raise UserAlreadyExistsError(f"Username '{validated}' is already taken.")

        user.username = validated
        self._users.save_user(user)
        return user.username

    def set_active_status(self, user_id: str, is_active: bool) -> bool:
        if not isinstance(is_active, bool):
            raise ValueError("is_active must be a boolean.")
        user = self._get_existing_user(user_id)
        user.is_active = is_active
        self._users.save_user(user)
        return user.is_active

    def deactivate_account(self, user_id: str) -> bool:
        return self.set_active_status(user_id, False)

    def activate_account(self, user_id: str) -> bool:
        return self.set_active_status(user_id, True)

    def delete_account(self, user_id: str, password: str) -> None:
        user = self._get_existing_user(user_id)
        if not isinstance(password, str) or not self._hasher.verify(
            password, user.password_hash
        ):
            raise InvalidCredentialsError("Password confirmation failed.")

        self._clear_attempt_state(user.id)
        self._users.delete_by_id(user.id)
        if self._on_account_deleted is not None:
            self._on_account_deleted(user.id)

    def _get_existing_user(self, user_id: str) -> User:
        if not isinstance(user_id, str) or not user_id.strip():
            raise ValueError("User id must be a non-empty string.")
        user = self._users.get_by_id(user_id.strip())
        if user is None:
            raise ValueError(f"User '{user_id.strip()}' not found.")
        return user