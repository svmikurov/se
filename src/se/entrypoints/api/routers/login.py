from datetime import timedelta
from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from se.application.users import AuthServiceProto

from ..core.config import settings
from ..deps import security
from ..di import MainContainer
from ..models import Token

AuthServiceDep = Annotated[
    AuthServiceProto,
    Depends(Provide[MainContainer.auth_service]),
]
FormDataDep = Annotated[
    OAuth2PasswordRequestForm,
    Depends(),
]

router = APIRouter()


# HTTP exceptions


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Incorrect username or password',
        headers={'WWW-Authenticate': 'Bearer'},
    )


# Routers


@router.post('/token')
@inject
async def login_access_token(
    form_data: FormDataDep,
    auth_service: AuthServiceDep,
) -> Token:
    user = await auth_service.authenticate(
        form_data.username, form_data.password
    )
    if not user:
        raise _unauthorized()

    access_token = security.create_access_token(
        user.id,
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    return Token(access_token=access_token)
