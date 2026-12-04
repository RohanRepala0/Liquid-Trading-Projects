import pytest

from edge_engine.store import Store


@pytest.fixture
def store():
    s = Store(":memory:")
    yield s
    s.close()
