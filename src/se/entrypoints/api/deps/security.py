from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from se.application.users import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='token')


def fake_decode_user(token: str) -> User:
    return User(
        username='Bob',
        password='secret',
    )


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> User:
    user = fake_decode_user(token)
    return user
