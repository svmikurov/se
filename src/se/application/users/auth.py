"""User authentication service."""

from pwdlib import PasswordHash

from .models import UserInDB
from .protocols import GetUserByNameRepoProto

password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash('dummy-password')


def get_password_hash(password: str) -> str:
    return password_hash.hash(password)


def _verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


class AuthService:
    def __init__(
        self,
        user_repo: GetUserByNameRepoProto,
    ) -> None:
        self._user_repo = user_repo

    async def authenticate(
        self, username: str, password: str
    ) -> UserInDB | None:
        user = await self._user_repo.get_by_username(username)
        if self._verify_password(user, password) is False:
            return None
        return user

    @staticmethod
    def _verify_password(user: UserInDB | None, password: str) -> bool:
        if not user:
            _verify_password(password, DUMMY_HASH)
            return False
        return _verify_password(password, user.hashed_password)
