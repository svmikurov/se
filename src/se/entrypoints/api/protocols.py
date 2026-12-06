from typing import Protocol

from se.domain import Question


class QuestionRepository(Protocol):
    async def get_all(self) -> list[Question]: ...
