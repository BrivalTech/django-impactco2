import dataclasses

import pytest

from impactco2.errors import DistanceInvalidError, OccupancyInvalidError, \
    LanguageInvalidError, TransportModeIdInvalidError
from impactco2.models import TransportQuery


def test_transport_query_default_values() -> None:
    query = TransportQuery(
        distance_km=10,
    )

    assert query.distance_km == 10
    assert query.occupancy == 1
    assert query.language == "fr"
    assert query.include_construction is False
    assert query.transport_mode_ids == ()


def test_transport_query_is_immutable() -> None:
    query = TransportQuery(distance_km=10)

    with pytest.raises(dataclasses.FrozenInstanceError):
        query.distance_km = 100  # type: ignore[misc]


@pytest.mark.parametrize("distance_km",[0, -5, 5001])
def test_transport_query_invalid_distance_km(distance_km: int) -> None:
    with pytest.raises(DistanceInvalidError):
        TransportQuery(distance_km= distance_km)


@pytest.mark.parametrize("occupancy",[0, -5, 10])
def test_transport_query_invalid_occupancy(occupancy: int) -> None:
    with pytest.raises(OccupancyInvalidError):
        TransportQuery(distance_km=10, occupancy=occupancy)


@pytest.mark.parametrize("language",["it", "de"])
def test_transport_query_invalid_language(language: str) -> None:
    with pytest.raises(LanguageInvalidError):
        TransportQuery(distance_km=10, language=language)


@pytest.mark.parametrize("mode_ids",[(0,1,2)])
def test_transport_query_invalid_mode_id(mode_ids: tuple) -> None:
    with pytest.raises(TransportModeIdInvalidError):
        TransportQuery(distance_km=10, transport_mode_ids=mode_ids)
