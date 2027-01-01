from types import TracebackType
from typing import Protocol, Self

from .models import UserBase, UserInDB


class HasID(Protocol):
    @property
    def id(self) -> int: ...


# User interfaces


class HasUserName(Protocol):
    @property
    def username(self) -> str: ...


class HasPassword(Protocol):
    @property
    def password(self) -> str: ...


class UserCreateProto(
    HasUserName,
    HasPassword,
    Protocol,
): ...


class UserUpdateProto(
    HasID,
    HasUserName,
    Protocol,
): ...


# Repository interfaces


class CreateUserRepoProto(Protocol):
    async def create(self, username: str, password_hash: str) -> UserBase: ...


class GetUserByIdRepoProto(Protocol):
    async def get_by_id(self, user_id: int) -> UserInDB | None: ...


class GetUserByNameRepoProto(Protocol):
    async def get_by_username(self, username: str) -> UserInDB | None: ...


class UpdateUserRepoProto(Protocol):
    async def update(self, сmd: UserUpdateProto) -> UserBase: ...


class UserRepoProto(
    CreateUserRepoProto,
    GetUserByIdRepoProto,
    GetUserByNameRepoProto,
    UpdateUserRepoProto,
    Protocol,
): ...


# Service interfaces


class AuthServiceProto(Protocol):
    async def authenticate(self, username: str, password: str) -> UserInDB: ...


# Unit Of Work


class UserUnitOfWork(Protocol):
    @property
    def user_repo(self) -> UserRepoProto: ...
    async def __aenter__(self) -> Self: ...
    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None: ...
    async def commit(self) -> None: ...
    async def rollback(self) -> None: ...
