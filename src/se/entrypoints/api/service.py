import asyncio
import random

from pydantic import ValidationError

from se.domain import Question
from se.infrastructure.transport import QuizTransport

from .protocols import QuestionRepository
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
        transport: QuizTransport,
        repository: QuestionRepository,
    ) -> None:
        self._transport: QuizTransport = transport
        self._repository: QuestionRepository = repository
        self._score: int = 0

    async def run(self) -> None:
        questions: list[Question] = await self._repository.get_all()

        for question in questions:
            await self._send_question(question)
            answer_msg: AnswerMessage = await self._wait_valid_answer(
                question.id
            )
            await self._process_answer(question, answer_msg.answer)
            await asyncio.sleep(1.5)

        await self._send_finish(total=len(questions))

    async def _send_question(self, question: Question) -> None:
        shuffled_options: list[str] = random.sample(
            question.options, k=len(question.options)
        )
        event = QuestionEvent(
            id=question.id,
            text=question.text,
            options=shuffled_options,
        )
        await self._transport.send_json(event.model_dump())

    async def _wait_valid_answer(self, expected_id: int) -> AnswerMessage:
        while True:
            raw_data = await self._transport.receive_json()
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
        await self._transport.send_json(event.model_dump())

    async def _send_finish(self, total: int) -> None:
        event = FinishEvent(score=self._score, total=total)
        await self._transport.send_json(event.model_dump())

    async def _send_error(self, message: str) -> None:
        event = ErrorEvent(message=message)
        await self._transport.send_json(event.model_dump())
