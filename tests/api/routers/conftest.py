import jwt
import pytest

from se.application.users import UserInDB, UserRepository
from se.application.users.auth import password_hash
from se.entrypoints.api.core.config import settings
from se.entrypoints.api.deps.security import ALGORITHM
from se.infrastructure.repositories.users import InMemoryUserRepository

USERNAME = 'alice'
PASSWORD = '123456'
USERS: list[UserInDB] = [
    UserInDB(
        id=1,
        username=USERNAME,
        hashed_password=password_hash.hash(PASSWORD),
    ),
    UserInDB(
        id=2,
        username='bob',
        hashed_password=password_hash.hash(PASSWORD),
    ),
]
LOGIN_FORM_DATA = {'username': USERNAME, 'password': PASSWORD}
ACCESS_TOKEN_EXPIRE_MINUTES = 9999999999


@pytest.fixture
def valid_token() -> bytes:
    payload = {'sub': USERNAME, 'exp': ACCESS_TOKEN_EXPIRE_MINUTES}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)
    return token


@pytest.fixture
def login_form_data() -> dict[str, str]:
    return {**LOGIN_FORM_DATA}


@pytest.fixture
def in_memory_user_repo() -> UserRepository:
    return InMemoryUserRepository(users=USERS)
