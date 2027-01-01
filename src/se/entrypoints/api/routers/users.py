"""Users API routers."""

from typing import NamedTuple

from fastapi import APIRouter, HTTPException, status

from se.application.users import UserBase
from se.application.users.uc import UserAlreadyExists

from ..deps.security import CurrentActiveUserDep
from ..di import CreateUserUseCaseDep, UpdateUserUseCaseDep
from ..models import UserCreateRequest, UserPublic, UserUpdateRequest

router = APIRouter(prefix='/users')


@router.post(
    '',
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    payload: UserCreateRequest,
    uc: CreateUserUseCaseDep,
) -> UserBase:
    """Create new user."""
    try:
        user = await uc.execute(payload)

    except UserAlreadyExists as err:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='The user with this username already exists in the system',
        ) from err

    return user


@router.patch(
    '/me',
    response_model=UserPublic,
)
async def update_user_me(
    payload: UserUpdateRequest,
    user: CurrentActiveUserDep,
    uc: UpdateUserUseCaseDep,
) -> UserBase:
    class Cmd(NamedTuple):
        id: int
        username: str

    user = await uc.execute(Cmd(user.id, payload.username))
    return user


@router.get('/me')
async def reade_users_me(user: CurrentActiveUserDep) -> UserBase:
    return user
