import copy
from unittest.mock import AsyncMock

import jwt
import pytest

from se.application.users import UserInDB, UserRepoProto
from se.application.users.auth import password_hash
from se.application.users.uc import CreateUserUseCaseProto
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
def valid_password() -> str:
    return PASSWORD


@pytest.fixture
def users() -> list[UserInDB]:
    return copy.deepcopy(USERS)


@pytest.fixture
def valid_token() -> bytes:
    payload = {'sub': USERNAME, 'exp': ACCESS_TOKEN_EXPIRE_MINUTES}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)
    return token


@pytest.fixture
def login_form_data() -> dict[str, str]:
    return {**LOGIN_FORM_DATA}


@pytest.fixture
def in_memory_user_repo(users: list[UserInDB]) -> UserRepoProto:
    return InMemoryUserRepository(users=users)


@pytest.fixture
def mock_create_user_uc() -> AsyncMock:
    return AsyncMock(spec=CreateUserUseCaseProto)
