from types import TracebackType
from typing import Protocol, Self

from ..models import UserInDB
from ..protocols import UserRepoProto


class InMemoryUserRepoProto(UserRepoProto, Protocol):
    @property
    def users(self) -> list[UserInDB]: ...
    @users.setter
    def users(self, items: list[UserInDB]) -> None: ...


class InMemoryUserUoW:
    def __init__(
        self,
        user_repo: InMemoryUserRepoProto,
    ) -> None:
        self._user_repo = user_repo
        self._snapshot: list[UserInDB] = []
        self._committed = False

    async def __aenter__(self) -> Self:
        self._snapshot = [u.model_copy() for u in self._user_repo.users]
        self.committed = False
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type is not None or not self.committed:
            await self.rollback()

    async def commit(self) -> None:
        self.committed = True

    async def rollback(self) -> None:
        self._user_repo.users = self._snapshot

    @property
    def user_repo(self) -> InMemoryUserRepoProto:
        return self._user_repo
