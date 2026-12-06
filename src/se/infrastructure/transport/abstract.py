from abc import ABC, abstractmethod
from typing import Any


class QuizTransport(ABC):
    @abstractmethod
    async def send_json(self, data: Any) -> None: ...
    @abstractmethod
    async def receive_json(self) -> Any: ...
