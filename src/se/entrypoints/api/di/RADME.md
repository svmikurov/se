# Dependency Injection

Пакет определяет переход управления зависимостями от библиотеки `dependency-injector`
в управление зависимостями фреймворком `fastapi`.

Пример:

```python
from typing import Annotated
from dependency_injector.wiring import Provide, inject
from fastapi import Depends


@inject
def get_create_user_uc(
    use_case: Annotated[
        CreateUserUseCaseProto,
        Depends(Provide[Container.create_user_uc]),
    ],
) -> CreateUserUseCaseProto:
    return use_case


CreateUserUseCaseDep = Annotated[
    CreateUserUseCaseProto,
    Depends(get_create_user_uc),
]
```