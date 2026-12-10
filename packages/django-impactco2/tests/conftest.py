import json
from pathlib import Path

import pytest

_FIXTURES = Path(__file__).parent / "fixtures"


def _load_fixture(name: str) -> object:
    path = _FIXTURES / name

    return json.loads(path.read_text())


@pytest.fixture
def transport_10km() -> object:
    return _load_fixture("transport_10km.json")


@pytest.fixture
def transport_100km_occupancy2_construction() -> object:
    return _load_fixture("transport_100km_occupancy2_construction.json")
