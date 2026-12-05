import asyncio
import random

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
    def __init__(
        self,
        websocket: WebSocket,
        questions: list[Question],
    ) -> None:
        self._ws = websocket
        self._questions = questions
        self._score = 0

    async def run(self) -> None:
        for question in self._questions:
            await self._send_question(question)
            answer_msg = await self._wait_valid_answer(question.id)
            await self._process_answer(question, answer_msg.answer)
            await asyncio.sleep(1.5)

        await self._send_finish()

    async def _send_question(self, question: Question) -> None:
        shuffled_options: list[str] = random.sample(
            question.options, k=len(question.options)
        )
        event = QuestionEvent(
            id=question.id,
            text=question.text,
            options=shuffled_options,
        )
        await self._ws.send_json(event.model_dump())

    async def _wait_valid_answer(self, expected_id: int) -> AnswerMessage:
        while True:
            raw_data = await self._ws.receive_json()
            try:
                msg = AnswerMessage.model_validate(raw_data)
            except ValidationError:
                await self._send_error('Некорректный формат данных')
                continue

            if msg.question_id != expected_id:
                await self._send_error('Ожидался ответ на другой вопрос')
                continue

            return msg

    async def _process_answer(
        self,
        question: Question,
        user_answer: str,
    ) -> None:
        is_correct = user_answer == question.correct
        if is_correct:
            self._score += 1

        event = ResultEvent(
            correct=is_correct,
            correct_answer=question.correct,
            score=self._score,
        )
        await self._ws.send_json(event.model_dump())

    async def _send_finish(self) -> None:
        event = FinishEvent(score=self._score, total=len(self._questions))
        await self._ws.send_json(event.model_dump())

    async def _send_error(self, message: str) -> None:
        event = ErrorEvent(message=message)
        await self._ws.send_json(event.model_dump())
