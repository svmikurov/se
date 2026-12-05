import asyncio

from fastapi import WebSocket
from pydantic import ValidationError

from .repository import Question
from .schemas import (
    AnswerMessage,
    ErrorEvent,
    FinishEvent,
    QuestionEvent,
    ResultEvent,
)


class QuizSession:
    def __init__(self, websocket: WebSocket, questions: list[Question]):
        self.ws = websocket
        self.questions = questions
        self.score = 0

    async def run(self):
        for question in self.questions:
            await self._send_question(question)
            answer_msg = await self._wait_valid_answer(question.id)
            await self._process_answer(question, answer_msg.answer)
            await asyncio.sleep(1.5)

        await self._send_finish()

    async def _send_question(self, question: Question):
        event = QuestionEvent(
            id=question.id,
            text=question.text,
            options=question.options,
        )
        await self.ws.send_json(event.model_dump())

    async def _wait_valid_answer(self, expected_id: int) -> AnswerMessage:
        while True:
            raw_data = await self.ws.receive_json()
            try:
                msg = AnswerMessage.model_validate(raw_data)
            except ValidationError:
                await self._send_error('Некорректный формат данных')
                continue

            if msg.question_id != expected_id:
                await self._send_error('Ожидался ответ на другой вопрос')
                continue

            return msg

    async def _process_answer(self, question: Question, user_answer: str):
        is_correct = user_answer == question.correct
        if is_correct:
            self.score += 1

        event = ResultEvent(
            correct=is_correct,
            correct_answer=question.correct,
            score=self.score,
        )
        await self.ws.send_json(event.model_dump())

    async def _send_finish(self):
        event = FinishEvent(score=self.score, total=len(self.questions))
        await self.ws.send_json(event.model_dump())

    async def _send_error(self, message: str):
        event = ErrorEvent(message=message)
        await self.ws.send_json(event.model_dump())
