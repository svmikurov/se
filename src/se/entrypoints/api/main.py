from pathlib import Path
from typing import Annotated, Any

import jwt
from fastapi import (
    Cookie,
    Depends,
    FastAPI,
    HTTPException,
    Response,
    WebSocket,
    WebSocketDisconnect,
    WebSocketException,
    status,
)
from fastapi.responses import HTMLResponse, RedirectResponse

from se.application.exercise import QuizSession
from se.application.users import AuthData
from se.infrastructure.repositories.question import InMemoryQuestionRepository
from se.infrastructure.repositories.user import (
    InMemoryUserRepository,
    User,
    UserRepository,
    password_hasher,
)

from .auth import (
    COOKIE_NAME,
)

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR: Path = BASE_DIR / 'templates'

SECRET_KEY = 'f623bc7764e9730bec57850d6e877d0b04aff645c24014e90ef557f93ef82484'

app = FastAPI(title='Quiz App')


# Utility methods
# ===============

_user_repo = InMemoryUserRepository()


def get_user_repo() -> UserRepository:
    return _user_repo


def get_repository() -> InMemoryQuestionRepository:
    return InMemoryQuestionRepository()


# Вспомогательная логика аутентификации


def _set_cookie(response: Response, user_id: int) -> None:
    token = jwt.encode({'sub': str(user_id)}, SECRET_KEY, algorithm='HS256')
    response.set_cookie(COOKIE_NAME, str(token), httponly=True, samesite='lax')


async def get_current_ws_user(
    quiz_session: str | None = Cookie(default=None, alias=COOKIE_NAME),
    repo: UserRepository = Depends(get_user_repo),  # noqa
) -> User:
    if not quiz_session:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
    try:
        payload: dict[str, Any] = jwt.decode(
            quiz_session, SECRET_KEY, algorithms=['HS256']
        )
        user = await repo.get_by_id(int(payload['sub']))
    except Exception:
        user = None

    if user is None:
        raise WebSocketException(code=status.WS_1008_POLICY_VIOLATION)
    return user


# Rooters
# =======


@app.get('/', response_class=HTMLResponse)
async def get_quiz_page() -> str:
    html_path = TEMPLATES_DIR / 'index.html'
    return html_path.read_text(encoding='utf-8')


@app.get('/login', response_class=HTMLResponse)
async def get_login_page() -> str:
    return (TEMPLATES_DIR / 'login.html').read_text(encoding='utf-8')


@app.post('/register', status_code=status.HTTP_201_CREATED)
async def register(
    data: AuthData,
    response: Response,
    repo: UserRepository = Depends(get_user_repo),  # noqa
) -> dict[str, str]:
    username = data.username.strip().lower()
    if await repo.get_by_username(username):
        raise HTTPException(status_code=400, detail='Имя занято')

    user = await repo.create(
        username, password_hasher.hash(data.password), data.question_timeout
    )
    _set_cookie(response, user.id)
    return {'username': user.username}


@app.post('/login')
async def login(
    data: AuthData,
    response: Response,
    repo: UserRepository = Depends(get_user_repo),  # noqa
) -> dict[str, str]:
    user = await repo.get_by_username(data.username.strip().lower())
    if not user or not password_hasher.verify(
        data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401, detail='Неверный логин или пароль'
        )

    _set_cookie(response, user.id)
    return {'username': user.username}


@app.get('/logout')
async def logout() -> RedirectResponse:
    res = RedirectResponse('/login', status_code=status.HTTP_302_FOUND)
    res.delete_cookie(COOKIE_NAME)
    return res


CurrentWsUser = Annotated[User, Depends(get_current_ws_user)]


# FIXME: Fix type ignore
@app.websocket('/ws')
async def websocket_quiz(
    websocket: WebSocket,
    user: CurrentWsUser,
) -> None:
    await websocket.accept()
    session = QuizSession(
        transport=websocket,  # type: ignore
        repository=get_repository(),
        question_timeout=user.question_timeout,
    )
    try:
        await session.run()
    except WebSocketDisconnect:
        pass
