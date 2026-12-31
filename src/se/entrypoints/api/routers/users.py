"""Users API routers."""

from typing import Annotated

from fastapi import APIRouter, Depends

from se.application.users import UserBase

from ..deps.security import get_current_active_user

CurrentActiveUserDep = Annotated[UserBase, Depends(get_current_active_user)]

router = APIRouter(prefix='/users')


@router.get('/me')
async def reade_users_me(user: CurrentActiveUserDep) -> UserBase:
    return user
