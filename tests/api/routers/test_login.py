from http import HTTPStatus

from fastapi.testclient import TestClient

from se.application.users import UserRepoProto
from se.entrypoints.api.main import container


def test_login_access_token(
    client: TestClient,
    in_memory_user_repo: UserRepoProto,
    login_form_data: dict[str, str],
) -> None:
    # Action
    with container.user_repo.override(in_memory_user_repo):
        response = client.post('/token', data=login_form_data)

        # Assert
        assert response.status_code == HTTPStatus.OK

        token = response.json()
        assert token['token_type'] == 'bearer'
