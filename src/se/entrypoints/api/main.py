"""Presentation API."""

import asyncio
from typing import Literal
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, ValidationError

DEBUG = True
PRESENTATION_HTML_PATH = 'src/se/entrypoints/api/index.html'

app = FastAPI(debug=DEBUG)

# 1. База вопросов (в реальном проекте можно загружать из БД или JSON)
QUESTIONS = [
    {
        "id": 1,
        "text": "Какой протокол работает поверх TCP и обеспечивает двустороннюю связь?",
        "options": ["HTTP/1.1", "WebSocket", "FTP", "SMTP"],
        "correct": "WebSocket",
    },
    {
        "id": 2,
        "text": "Какой тег лучше использовать для кликабельных вариантов ответа?",
        "options": ["<div>", "<span>", "<button>", "<p>"],
        "correct": "<button>",
    },
    {
        "id": 3,
        "text": "Что запрещает const для объекта в JavaScript?",
        "options": [
            "Изменение свойств объекта",
            "Перезапись самой переменной",
            "Передачу объекта в функцию",
            "Чтение свойств",
        ],
        "correct": "Перезапись самой переменной",
    },
]


# 2. Схемы валидации входящих сообщений через Pydantic
class AnswerMessage(BaseModel):
    type: Literal["answer"]
    question_id: int
    answer: str


# 3. Отдача HTML-страницы (предполагаем, что твой код лежит в index.html)
@app.get("/")
async def get_quiz_page():
    with open(PRESENTATION_HTML_PATH, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


# 4. Логика WebSocket-викторины
@app.websocket("/ws")
async def websocket_quiz(websocket: WebSocket):
    await websocket.accept()
    score = 0

    try:
        for q in QUESTIONS:
            # Отправляем вопрос клиенту (БЕЗ правильного ответа!)
            await websocket.send_json({
                "type": "question",
                "id": q["id"],
                "text": q["text"],
                "options": q["options"],
            })

            # Ждём валидный ответ именно на текущий вопрос
            while True:
                raw_data = await websocket.receive_json()

                try:
                    msg = AnswerMessage.model_validate(raw_data)
                except ValidationError:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Некорректный формат данных от клиента",
                    })
                    continue

                # Защита от устаревших или поддельных ID вопросов
                if msg.question_id != q["id"]:
                    await websocket.send_json({
                        "type": "error",
                        "message": "Ожидался ответ на другой вопрос",
                    })
                    continue

                break  # Валидный ответ получен, выходим из цикла ожидания

            # Проверяем правильность и обновляем счёт
            is_correct = msg.answer == q["correct"]
            if is_correct:
                score += 1

            await websocket.send_json({
                "type": "result",
                "correct": is_correct,
                "correct_answer": q["correct"],
                "score": score,
            })

            # Пауза 1.5 секунды, чтобы игрок успел увидеть подсветку (зелёный/красный)
            await asyncio.sleep(1.5)

        # Все вопросы пройдены — отправляем финал
        await websocket.send_json({
            "type": "finish",
            "score": score,
            "total": len(QUESTIONS),
        })

    except WebSocketDisconnect:
        # Клиент закрыл вкладку или потерял сеть — штатно завершаем сессию без ошибок в логах
        print("Игрок отключился до завершения викторины")
