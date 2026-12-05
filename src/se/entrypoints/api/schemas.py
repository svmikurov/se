from typing import Literal

from pydantic import BaseModel

# Входящее сообщение от клиента


class AnswerMessage(BaseModel):
    type: Literal['answer']
    question_id: int
    answer: str


# Исходящие сообщения от сервера


class QuestionEvent(BaseModel):
    type: Literal['question'] = 'question'
    id: int
    text: str
    options: list[str]


class ResultEvent(BaseModel):
    type: Literal['result'] = 'result'
    correct: bool
    correct_answer: str
    score: int


class FinishEvent(BaseModel):
    type: Literal['finish'] = 'finish'
    score: int
    total: int


class ErrorEvent(BaseModel):
    type: Literal['error'] = 'error'
    message: str
