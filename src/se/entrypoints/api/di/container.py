from dependency_injector import containers, providers

from se.application.users import AuthService
from se.application.users.uc import CreateUserUseCase, UpdateUserUseCase
from se.application.users.uow import InMemoryUserUoW
from se.infrastructure.repositories.users import InMemoryUserRepository


class MainContainer(containers.DeclarativeContainer):
    # Repositories
    user_repo = providers.Factory(
        InMemoryUserRepository,
    )

    # Units of Work
    user_uow = providers.Factory(
        InMemoryUserUoW,
        user_repo=user_repo,
    )

    # Use cases
    create_user_uc = providers.Factory(
        CreateUserUseCase,
        uow=user_uow,
    )
    update_user_uc = providers.Factory(
        UpdateUserUseCase,
        uow=user_uow,
    )

    # Services
    auth_service = providers.Factory(
        AuthService,
        user_repo=user_repo,
    )
