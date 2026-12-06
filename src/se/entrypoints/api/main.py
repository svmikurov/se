from pathlib import Path

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from se.infrastructure.repositories.question import InMemoryQuestionRepository

from .protocols import QuestionRepository
from .service import QuizSession

app = FastAPI(title='Quiz App')
BASE_DIR = Path(__file__).resolve().parent


def get_repository() -> InMemoryQuestionRepository:
    return InMemoryQuestionRepository()


@app.get('/', response_class=HTMLResponse)
async def get_quiz_page() -> str:
    html_path = BASE_DIR / 'templates' / 'index.html'
    return html_path.read_text(encoding='utf-8')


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
