from pathlib import Path

from fastapi import Depends, FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from .repository import QuestionRepository
from .service import QuizSession

app = FastAPI(title='Quiz App')
BASE_DIR = Path(__file__).resolve().parent


def get_repository() -> QuestionRepository:
    return QuestionRepository()


@app.get('/', response_class=HTMLResponse)
async def get_quiz_page() -> str:
    html_path = BASE_DIR / 'templates' / 'index.html'
    return html_path.read_text(encoding='utf-8')


@app.websocket('/ws')
async def websocket_quiz(
    websocket: WebSocket,
    repo: QuestionRepository = Depends(get_repository),  # noqa: B008
) -> None:
    await websocket.accept()
    session = QuizSession(websocket=websocket, questions=repo.get_all())
    try:
        await session.run()
    except WebSocketDisconnect:
        print('Игрок отключился до завершения викторины')
