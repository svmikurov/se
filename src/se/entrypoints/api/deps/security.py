from datetime import UTC, datetime, timedelta
from typing import Annotated, Any

import jwt
from dependency_injector.wiring import Provide, inject
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pydantic import ValidationError

from se.application.users import UserInDB, UserRepository

from ..core.config import settings
from ..di import MainContainer
from ..models import TokenPayload

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='token')

TokenDep = Annotated[
    str,
    Depends(oauth2_scheme),
]
UserRepoDep = Annotated[
    UserRepository,
    Depends(Provide[MainContainer.user_repo]),
]

ALGORITHM = 'HS256'


# HTTP exceptions


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Could not validate credentials',
        headers={'WWW-Authenticate': 'Bearer'},
    )


def _inactive_user() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail='Inactive user',
    )


# User


# HACK: Implement user getting
async def get_user_by_username(token: str) -> UserInDB:
    return UserInDB(
        id=1,
        username='test_user',
        hashed_password='',
    )


@inject
async def get_current_user(
    token: TokenDep,
    user_repo: UserRepoDep,
) -> UserInDB:
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[ALGORITHM]
        )
        token_payload = TokenPayload(**payload)
    except (jwt.InvalidTokenError, ValidationError) as err:
        raise _unauthorized() from err

    user = await user_repo.get_by_username(token_payload.sub)
    if not user:
        raise _unauthorized()

    return user


CurrentUserDep = Annotated[UserInDB, Depends(get_current_user)]


async def get_current_active_user(current_user: CurrentUserDep) -> UserInDB:
    if not current_user.is_active:
        raise _inactive_user()
    return current_user


# Password & token


def create_access_token(subject: str | Any, expires_delta: timedelta) -> str:
    expire = datetime.now(UTC) + expires_delta
    to_encode = {'exp': expire, 'sub': str(subject)}
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=ALGORITHM,
    )
    return str(encoded_jwt)
