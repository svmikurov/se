from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from fastapi import Cookie, WebSocketException, status

SECRET_KEY: str = 'super-secret-change-me-in-prod'
ALGORITHM: str = 'HS256'
COOKIE_NAME: str = 'quiz_session'
ACCESS_TOKEN_EXPIRE_MINUTES: int = 120


@dataclass(frozen=True)
class User:
    username: str
    question_timeout: float


# Инмемори-база пользователей (имя -> профиль с настройками)
USERS_DB: dict[str, User] = {
    'alice': User(username='Alice', question_timeout=5.0),
    'bob': User(username='Bob', question_timeout=15.0),
}


def create_access_token(username: str) -> bytes:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload: dict[str, Any] = {
        'sub': username,
        'exp': expire,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_ws_user(
    quiz_session: str | None = Cookie(default=None, alias=COOKIE_NAME),
) -> User:
    if quiz_session is None:
        raise WebSocketException(
            code=status.WS_1008_POLICY_VIOLATION,
            reason='Missing session cookie',
        )

    try:
        payload: dict[str, Any] = jwt.decode(
            quiz_session,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )
        username: Any = payload.get('sub')
        if not isinstance(username, str) or username not in USERS_DB:
            raise ValueError('Unknown user')
    except (jwt.PyJWTError, ValueError) as err:
        raise WebSocketException(
            code=status.WS_1008_POLICY_VIOLATION,
            reason='Invalid or expired token',
        ) from err

    return USERS_DB[username]
