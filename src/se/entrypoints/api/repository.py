from dataclasses import dataclass


@dataclass(frozen=True)
class Question:
    id: int
    text: str
    options: list[str]
    correct: str


class QuestionRepository:
    def __init__(self) -> None:
        self._questions = [
            Question(
                id=1,
                text="""
                Какой протокол работает поверх TCP
                и обеспечивает двустороннюю связь?
                """,
                options=['HTTP/1.1', 'WebSocket', 'FTP', 'SMTP'],
                correct='WebSocket',
            ),
            Question(
                id=2,
                text="""Какой тег лучше использовать
                для кликабельных вариантов ответа?
                """,
                options=['<div>', '<span>', '<button>', '<p>'],
                correct='<button>',
            ),
            Question(
                id=3,
                text='Что запрещает const для объекта в JavaScript?',
                options=[
                    'Изменение свойств объекта',
                    'Перезапись самой переменной',
                    'Передачу объекта в функцию',
                    'Чтение свойств',
                ],
                correct='Перезапись самой переменной',
            ),
        ]

    def get_all(self) -> list[Question]:
        return self._questions
