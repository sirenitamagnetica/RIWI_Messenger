import pytest

from app.infrastructure.database.connection import close_pool, open_pool


@pytest.fixture(scope="session", autouse=True)
def _db_pool():
    open_pool()
    yield
    close_pool()
