from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import Depends

from se.application.users import (
    AuthServiceProto,
    CreateUserUseCaseProto,
    GetUserByNameRepoProto,
    UpdateUserUseCaseProto,
)
from se.entrypoints.di import Container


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


@inject
def get_update_user_uc(
    use_case: Annotated[
        UpdateUserUseCaseProto,
        Depends(Provide[Container.update_user_uc]),
    ],
) -> UpdateUserUseCaseProto:
    return use_case


UpdateUserUseCaseDep = Annotated[
    UpdateUserUseCaseProto,
    Depends(get_update_user_uc),
]


@inject
def get_user_repo(
    repo: Annotated[
        GetUserByNameRepoProto,
        Depends(Provide[Container.user_repo]),
    ],
) -> GetUserByNameRepoProto:
    return repo


UserRepoDep = Annotated[
    GetUserByNameRepoProto,
    Depends(get_user_repo),
]


@inject
def get_auth_service(
    auth_service: Annotated[
        AuthServiceProto,
        Depends(Provide[Container.auth_service]),
    ],
) -> AuthServiceProto:
    return auth_service


AuthServiceDep = Annotated[
    AuthServiceProto,
    Depends(get_auth_service),
]
