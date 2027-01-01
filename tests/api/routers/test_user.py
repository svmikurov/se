from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING

import pytest

from se.application.users import UserInDB
from se.entrypoints.api.main import container

from .conftest import USERNAME

if TYPE_CHECKING:
    from fastapi.testclient import TestClient

    from se.application.users import UserRepoProto


# Create user tests


@pytest.mark.asyncio
async def test_create(
    client: TestClient,
    in_memory_user_repo: UserRepoProto,
    valid_password: str,
) -> None:
    payload = {'username': 'dave', 'password': valid_password}

    with container.user_repo.override(in_memory_user_repo):
        response = client.post('/users', json=payload)

        assert response.status_code == HTTPStatus.CREATED, response.text
        assert await in_memory_user_repo.get_by_username(payload['username'])


@pytest.mark.parametrize(
    'payload',
    [
        {'username': 'dave'},
        {'password': '123'},
        {'username': '', 'password': '123'},
        {'username': 'dave', 'password': ''},
        {'username': 'dave', 'password': 123},
    ],
)
def test_create_user_validation_error(
    payload: dict[str, object],
    client: TestClient,
    in_memory_user_repo: UserRepoProto,
) -> None:
    with container.user_repo.override(in_memory_user_repo):
        response = client.post('/users', json=payload)

        assert response.status_code == HTTPStatus.UNPROCESSABLE_CONTENT


def test_create_already_exists(
    users: list[UserInDB],
    client: TestClient,
    in_memory_user_repo: UserRepoProto,
    valid_password: str,
) -> None:
    payload = {'username': users[0].username, 'password': valid_password}

    with container.user_repo.override(in_memory_user_repo):
        response = client.post('/users', json=payload)

        assert response.status_code == HTTPStatus.CONFLICT


# Update user tests


@pytest.mark.asyncio
async def test_update_user_me(
    client: TestClient,
    in_memory_user_repo: UserRepoProto,
    valid_token: bytes,
) -> None:
    # Arrange
    user = await in_memory_user_repo.get_by_username(USERNAME)
    assert user
    assert user.username

    updated_name = 'updated_name'
    data = {'username': updated_name}

    # Act
    with container.user_repo.override(in_memory_user_repo):
        r = client.patch(
            '/users/me',
            headers={'Authorization': f'Bearer {valid_token!s}'},
            json=data,
        )

        # Assert
        # - returns status OK
        assert r.status_code == HTTPStatus.OK

        # - user data was updated in storage
        updated_user = await in_memory_user_repo.get_by_id(user.id)
        assert updated_user
        assert updated_user.username == updated_name

        # - returns updated user data
        assert updated_name in r.json().values()


# Read user tests


def test_me(
    client: TestClient,
    in_memory_user_repo: UserRepoProto,
    valid_token: bytes,
) -> None:
    with container.user_repo.override(in_memory_user_repo):
        response = client.get(
            'users/me',
            headers={'Authorization': f'Bearer {valid_token!s}'},
        )

        assert response.status_code == HTTPStatus.OK
