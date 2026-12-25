from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from fastapi.testclient import TestClient

from se.entrypoints.api.main import app

if TYPE_CHECKING:
    from typing import Callable, Generator


@pytest.fixture(scope='module')
def client() -> Generator[TestClient]:
    with TestClient(app) as client:
        yield client


@pytest.fixture
def term_items_factory() -> Callable[[int], list[dict[str, int]]]:
    def _create_items(count: int = 3) -> list[dict[str, int]]:
        return [
            {'id': i, 'definition_id': i, 'explanation_id': i}
            for i in range(1, count + 1)
        ]

    return _create_items
