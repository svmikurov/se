from __future__ import annotations

from typing import TYPE_CHECKING

from se.application.users.protocols import UserUnitOfWork

from ..auth import get_password_hash

if TYPE_CHECKING:
    from ..models import UserBase
    from ..protocols import (
        UserCreateProto,
        UserRepoProto,
        UserUpdateProto,
    )


class BaseUserUseCase:  # noqa: B903
    def __init__(
        self,
        user_repo: UserRepoProto,
    ) -> None:
        self._user_repo = user_repo


class CreateUserUseCase:
    def __init__(self, uow: UserUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, cmd: UserCreateProto) -> UserBase:
        password_hash = get_password_hash(cmd.password)
        async with self._uow as uow:
            user = await uow.user_repo.create(cmd.username, password_hash)
            await uow.commit()
            return user


class UpdateUserUseCase:
    def __init__(self, uow: UserUnitOfWork) -> None:
        self._uow = uow

    async def execute(self, cmd: UserUpdateProto) -> UserBase:
        async with self._uow as uow:
            user = await uow.user_repo.update(cmd)
            await uow.commit()
            return user
