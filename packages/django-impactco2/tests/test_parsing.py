import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from impactco2.errors import UnexpectedResponseError
from impactco2.parsing import parse_transport_response

_FIXTURES = Path(__file__).parent / "fixtures"


def _load_fixture(name: str) -> object:
    chemin = _FIXTURES / name

    return json.loads(chemin.read_text())


def test_parse_transport_10km() -> None:
    data = _load_fixture("transport_10km.json")
    today = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
    response = parse_transport_response(data, today)

    assert len(response.emissions) == 3
    assert response.emissions[0].mode_id == 2
    assert response.emissions[0].kg_co2e_per_person == pytest.approx(0.023, rel=1e-3)
    assert response.warning is None
    assert response.fetched_at == today


def test_parse_transport_100km() -> None:
    data = _load_fixture("transport_100km_occupancy2_construction.json")
    today = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
    response = parse_transport_response(data, today)
    value_for_10km_id_7 = 0.0

    assert len(response.emissions) == 3
    assert response.emissions[0].mode_id == 2
    assert response.emissions[0].kg_co2e_per_person == pytest.approx(0.293, rel=1e-3)
    assert response.emissions[2].kg_co2e_per_person != value_for_10km_id_7


def test_transport_10km_emission_0_returns_a_float() -> None:
    data = _load_fixture("transport_10km.json")
    today = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
    response = parse_transport_response(data, today)

    assert isinstance(response.emissions[2].kg_co2e_per_person, float)


@pytest.mark.parametrize(
    "transport_json",
    [
        {"data": "pas une liste"},
        {"data": ["texte"]},
        [],
        {"id": 2, "name": "TGV", "value": 0.293},
        {"data": [{"id": "2", "name": "TGV", "value": 0.293}]},
        {"data": [{"id": 2, "name": 23, "value": 0.293}]},
        {"data": [{"id": 2, "name": "TGV", "value": True}]},
        {"data": [{"id": 2, "name": "TGV"}]},
        {"data": [{"id": None, "name": "TGV", "value": 0.293}]},
        {"data": [{"id": True, "name": "TGV", "value": 0.293}]},
        {"data": [{"id": 2, "name": "TGV", "value": "0.293"}]},
        {"data": [], "warning": 42},
    ],
)
def test_parse_invalid_response_raises(transport_json: object) -> None:
    today = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)

    with pytest.raises(UnexpectedResponseError):
        parse_transport_response(transport_json, today)
