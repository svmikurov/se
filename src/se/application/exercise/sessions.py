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
    """Test exercise session."""

    def __init__(
        self,
        transport: QuizTransport,
        repository: QuestionRepository,
        question_timeout: float = 3.0,
        answer_timeout: float = 3.0,
    ) -> None:
        self._transport: QuizTransport = transport
        self._repository: QuestionRepository = repository
        self._question_timeout: float = question_timeout
        self._answer_timeout: float = answer_timeout
        self._score: int = 0

    async def run(self) -> None:
        questions: list[Question] = await self._repository.get_all()

        for question in questions:
            await self._send_question(question)

            try:
                answer_msg: AnswerMessage = await asyncio.wait_for(
                    self._wait_valid_answer(question.id),
                    timeout=self._question_timeout,
                )
                await self._process_answer(question, answer_msg.answer)

            except asyncio.TimeoutError:
                await self._process_timeout(question)

            # Пользователю предоставляется время для
            # ознакомления с верным ответом и счетом.
            await asyncio.sleep(self._answer_timeout)

        await self._send_finish(total=len(questions))

    async def _send_question(self, question: Question) -> None:
        shuffled_options: list[str] = random.sample(
            question.options, k=len(question.options)
        )
        event = QuestionEvent(
            id=question.id,
            text=question.text,
            options=shuffled_options,
            time_limit=self._question_timeout,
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
            timeout=False,
            correct_answer=question.correct,
            score=self._score,
        )
        await self._transport.send_json(event.model_dump())

    async def _process_timeout(
        self,
        question: Question,
    ) -> None:
        event = ResultEvent(
            correct=False,
            timeout=True,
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
