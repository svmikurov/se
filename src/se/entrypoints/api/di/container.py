from dependency_injector import containers, providers

from se.application.users import AuthService
from se.infrastructure.repositories.users import InMemoryUserRepository


class MainContainer(containers.DeclarativeContainer):
    user_repo = providers.Factory(
        InMemoryUserRepository,
    )
    auth_service = providers.Factory(
        AuthService,
        user_repo=user_repo,
    )
