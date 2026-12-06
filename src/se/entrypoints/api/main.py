from pathlib import Path

from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    Response,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from fastapi.responses import HTMLResponse, RedirectResponse

from se.application.exercise import QuestionRepository, QuizSession
from se.application.exercise.schemas import LoginRequest
from se.infrastructure.repositories.question import InMemoryQuestionRepository

from .auth import (
    COOKIE_NAME,
    USERS_DB,
    create_access_token,
)

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR: Path = BASE_DIR / 'templates'

app = FastAPI(title='Quiz App')


def get_repository() -> InMemoryQuestionRepository:
    return InMemoryQuestionRepository()


@app.get('/', response_class=HTMLResponse)
async def get_quiz_page() -> str:
    html_path = TEMPLATES_DIR / 'index.html'
    return html_path.read_text(encoding='utf-8')


@app.get('/login', response_class=HTMLResponse)
async def get_login_page() -> str:
    return (TEMPLATES_DIR / 'login.html').read_text(encoding='utf-8')


@app.post('/login')
async def login(data: LoginRequest, response: Response) -> dict[str, str]:
    key = data.username.lower().strip()
    if key not in USERS_DB:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Пользователь не найден',
        )

    token = create_access_token(key)
    response.set_cookie(
        key=COOKIE_NAME,
        value=str(token),
        httponly=True,  # Защита от доступа из JS (XSS)
        samesite='lax',  # Защита от CSRF
        max_age=7200,
    )
    return {'status': 'ok', 'username': USERS_DB[key].username}


@app.get('/logout')
async def logout() -> RedirectResponse:
    response = RedirectResponse(
        url='/login', status_code=status.HTTP_302_FOUND
    )
    response.delete_cookie(key=COOKIE_NAME)
    return response


# FIXME: Fix type ignore
@app.websocket('/ws')
async def websocket_quiz(
    websocket: WebSocket,
    repo: QuestionRepository = Depends(get_repository),  # noqa: B008
) -> None:
    await websocket.accept()
    session = QuizSession(transport=websocket, repository=repo)  # type: ignore[arg-type]
    try:
        await session.run()
    except WebSocketDisconnect:
        print('Игрок отключился до завершения викторины')
