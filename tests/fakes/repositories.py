from se.domain import Question


class FakeQuestionRepository:
    def __init__(self, questions: list[Question] | None = None) -> None:
        self._questions: list[Question] = (
            questions
            if questions is not None
            else [
                Question(id=1, text='2 + 2?', options=['3', '4'], correct='4'),
                Question(
                    id=2,
                    text='Столица Франции?',
                    options=['Париж', 'Рим'],
                    correct='Париж',
                ),
            ]
        )

    async def get_all(self) -> list[Question]:
        return self._questions
