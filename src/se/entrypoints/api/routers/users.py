"""Users API routers."""

from fastapi import APIRouter, HTTPException

USERS: list[dict[str, str]] = [{'username': 'Sergei'}, {'username': 'Anna'}]
MY_NAME = 'Sergei'

router = APIRouter()


@router.get('/users/')
def read_users() -> list[dict[str, str]]:
    return USERS


@router.get('/users/me/')
def reade_users_me() -> dict[str, str]:
    user = next((u for u in USERS if u['username'] == MY_NAME), None)
    if user is None:
        raise HTTPException(status_code=404, detail='User not found')
    return {'username': user['username']}


@router.get('/users/{username}')
def read_user(username: str) -> dict[str, str]:
    user = next((u for u in USERS if u['username'] == username), None)
    if user is None:
        raise HTTPException(status_code=404, detail='User not found')
    return {'username': user['username']}
