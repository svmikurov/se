from pwdlib import PasswordHash

from se.application.users import UserBase, UserInDB, UserUpdateProto
from se.application.users.uc.exceptions import UserAlreadyExists, UserNotExists

password_hash = PasswordHash.recommended()


class InMemoryUserRepository:
    def __init__(
        self,
        users: list[UserInDB] | None = None,
    ) -> None:
        self._users = (
            [u.model_copy() for u in users] if users is not None else []
        )
        self._next_id = (
            max(user.id for user in self._users) if self._users else 0
        ) + 1

    async def get_by_id(self, user_id: int) -> UserInDB | None:
        return next(
            (u for u in self._users if u.id == user_id),
            None,
        )

    async def get_by_username(self, username: str) -> UserInDB | None:
        return next(
            (u for u in self._users if u.username == username),
            None,
        )

    async def create(self, username: str, password_hash: str) -> UserInDB:
        if await self.get_by_username(username):
            raise UserAlreadyExists
        user = UserInDB(
            id=self._next_id,
            username=username,
            hashed_password=password_hash,
        )
        self._next_id += 1
        self._users.append(user)
        return user

    async def update(self, cmd: UserUpdateProto) -> UserBase:
        user = await self.get_by_id(cmd.id)
        if not user:
            raise UserNotExists(f'User with id={cmd.id} not found')

        new_username = cmd.username
        if new_username and new_username != user.username:
            if any(u.username == new_username for u in self._users):
                raise UserAlreadyExists(
                    f'Username {new_username!r} already exists'
                )
            user.username = new_username

        return UserBase.model_validate(user)

    @property
    def users(self) -> list[UserInDB]:
        return self._users

    @users.setter
    def users(self, items: list[UserInDB]) -> None:
        self._users = items
