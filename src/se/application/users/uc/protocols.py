from typing import Protocol

from ..models import UserBase
from ..protocols import UserCreateProto, UserUpdateProto


class CreateUserUseCaseProto(Protocol):
    async def execute(self, cmd: UserCreateProto) -> UserBase: ...


class UpdateUserUseCaseProto(Protocol):
    async def execute(self, cmd: UserUpdateProto) -> UserBase: ...
