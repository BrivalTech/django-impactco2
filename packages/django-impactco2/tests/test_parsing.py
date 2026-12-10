
from datetime import UTC, datetime

import pytest

from impactco2.errors import UnexpectedResponseError
from impactco2.parsing import parse_transport_response


_FETCHED_AT = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)



def test_parse_transport_10k(transport_10km: object) -> None:
    data = transport_10km
    response = parse_transport_response(data, _FETCHED_AT)

    assert len(response.emissions) == 3
    assert response.emissions[0].mode_id == 2
    assert response.emissions[0].kg_co2e_per_person == pytest.approx(0.023, rel=1e-3)
    assert response.warning is None
    assert response.fetched_at == _FETCHED_AT


def test_parse_transport_100km(
        transport_100km_occupancy2_construction: object
) -> None:
    data = transport_100km_occupancy2_construction
    response = parse_transport_response(data, _FETCHED_AT)

    assert len(response.emissions) == 3
    assert response.emissions[0].mode_id == 2
    assert response.emissions[0].kg_co2e_per_person == pytest.approx(0.293, rel=1e-3)
    assert response.emissions[2].kg_co2e_per_person != pytest.approx(0.0, rel=1e-3)


def test_transport_10km_emission_0_returns_a_float(
        transport_10km: object
) -> None:
    data = transport_10km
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
    ],
)
def test_parse_invalid_response_raises(transport_json: object) -> None:
    with pytest.raises(UnexpectedResponseError):
        parse_transport_response(transport_json, _FETCHED_AT)


def test_parse_reads_warning() -> None:
    data = {
        "data": [{"id": 2, "name": "TGV", "value": 0.023}],
        "warning": "La requete n'est pas authentifiée.",
    }

    result = parse_transport_response(data, _FETCHED_AT)

    assert result.warning == "La requete n'est pas authentifiée."
