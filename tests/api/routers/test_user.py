from http import HTTPStatus

import pytest
from fastapi.testclient import TestClient

from se.application.users import UserRepository
from se.entrypoints.api.main import container


@pytest.mark.asyncio
def test_create(
    client: TestClient,
    in_memory_user_repo: UserRepository,
) -> None:
    with container.user_repo.override(in_memory_user_repo):
        response = client.post('/users')
        
        assert response.status_code == HTTPStatus.CREATED


@pytest.mark.asyncio
async def test_me(
    client: TestClient,
    in_memory_user_repo: UserRepository,
    valid_token: bytes,
) -> None:
    with container.user_repo.override(in_memory_user_repo):
        response = client.get(
            'users/me',
            headers={'Authorization': f'Bearer {valid_token!s}'},
        )

        assert response.status_code == HTTPStatus.OK, response.text
