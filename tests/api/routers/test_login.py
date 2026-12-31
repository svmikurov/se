from http import HTTPStatus

from fastapi.testclient import TestClient

from se.application.users import UserRepository
from se.entrypoints.api.main import container


def test_login_access_token(
    client: TestClient,
    in_memory_user_repo: UserRepository,
    login_form_data: dict[str, str],
) -> None:
    with container.user_repo.override(in_memory_user_repo):
        # Action
        response = client.post('/token', data=login_form_data)

        # Assert
        assert response.status_code == HTTPStatus.OK

        token = response.json()
        assert token['token_type'] == 'bearer'

        print(f'{token = }')
