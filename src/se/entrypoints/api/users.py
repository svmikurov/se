from dataclasses import dataclass
from typing import Protocol

from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()


@dataclass
class User:
    id: int
    username: str
    password_hash: str
    question_timeout: float = 15.0


# Контракт для продакшена: любой репозиторий (InMemory или Postgres)
# обязан иметь эти методы
class UserRepository(Protocol):
    async def get_by_id(self, user_id: int) -> User | None: ...
    async def get_by_username(self, username: str) -> User | None: ...
    async def create(
        self,
        username: str,
        password_hash: str,
        timeout: float,
    ) -> User: ...


# Реализация в памяти (для старта без поднятия БД)
class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users: dict[int, User] = {
            1: User(
                1,
                'alice',
                password_hasher.hash('123456'),
                question_timeout=5.0,
            ),
            2: User(
                2,
                'bob',
                password_hasher.hash('123456'),
                question_timeout=15.0,
            ),
        }
        self._next_id = 3

    async def get_by_id(self, user_id: int) -> User | None:
        return self._users.get(user_id)

    async def get_by_username(self, username: str) -> User | None:
        return next(
            (u for u in self._users.values() if u.username == username), None
        )

    async def create(
        self, username: str, password_hash: str, timeout: float
    ) -> User:
        user = User(self._next_id, username, password_hash, timeout)
        self._users[self._next_id] = user
        self._next_id += 1
        return user
