import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from impactco2.errors import UnexpectedResponseError
from impactco2.parsing import parse_transport_response

_FIXTURES = Path(__file__).parent / "fixtures"
_FETCHED_AT = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def _load_fixture(name: str) -> object:
    path = _FIXTURES / name

    return json.loads(path.read_text())


def test_parse_transport_10km() -> None:
    data = _load_fixture("transport_10km.json")
    response = parse_transport_response(data, _FETCHED_AT)

    assert len(response.emissions) == 3
    assert response.emissions[0].mode_id == 2
    assert response.emissions[0].kg_co2e_per_person == pytest.approx(0.023, rel=1e-3)
    assert response.warning is None
    assert response.fetched_at == _FETCHED_AT


def test_parse_transport_100km() -> None:
    data = _load_fixture("transport_100km_occupancy2_construction.json")
    response = parse_transport_response(data, _FETCHED_AT)

    assert len(response.emissions) == 3
    assert response.emissions[0].mode_id == 2
    assert response.emissions[0].kg_co2e_per_person == pytest.approx(0.293, rel=1e-3)
    assert response.emissions[2].kg_co2e_per_person != pytest.approx(0.0,
                                                                     rel=1e-3)


def test_transport_10km_emission_0_returns_a_float() -> None:
    data = _load_fixture("transport_10km.json")
    response = parse_transport_response(data, _FETCHED_AT)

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
        {"data": [...], "warning": "La requete n'est pas authentifiée."}
    ],
)
def test_parse_invalid_response_raises(transport_json: object) -> None:
    with pytest.raises(UnexpectedResponseError):
        parse_transport_response(transport_json, _FETCHED_AT)


@pytest.mark.parametrize(
    "transport_json",
    [
        {"data": [...], "warning": "La requete n'est pas authentifiée."}
    ],
)
def test_parse_with_warningresponse_raises(transport_json: object) -> None:
    with pytest.raises(UnexpectedResponseError):
        parse_transport_response(transport_json, _FETCHED_AT)

    warning_message = transport_json.get("warning")
    assert warning_message == "La requete n'est pas authentifiée."
