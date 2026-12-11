import dataclasses
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from impactco2.errors import InvalidQueryError
from impactco2.models import TransportQuery, TransportResult

_FETCHED_AT = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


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


@pytest.mark.parametrize("distance_km", [0, -5, 5001])
def test_transport_query_invalid_distance_km(distance_km: int) -> None:
    with pytest.raises(InvalidQueryError):
        TransportQuery(distance_km=distance_km)


def test_transport_query_valid_distance_km() -> None:
    query1 = TransportQuery(distance_km=1)
    query2 = TransportQuery(distance_km=5000)

    assert query1.distance_km == 1
    assert query2.distance_km == 5000


@pytest.mark.parametrize("occupancy", [0, -5, 10])
def test_transport_query_invalid_occupancy(occupancy: int) -> None:
    with pytest.raises(InvalidQueryError):
        TransportQuery(distance_km=10, occupancy=occupancy)


def test_transport_query_valid_occupancy() -> None:
    query1 = TransportQuery(distance_km=10)
    query2 = TransportQuery(distance_km=10, occupancy=9)

    assert query1.occupancy == 1
    assert query2.occupancy == 9


@pytest.mark.parametrize("language", ["it", "de"])
def test_transport_query_invalid_language(language: str) -> None:
    with pytest.raises(InvalidQueryError):
        TransportQuery(distance_km=10, language=language)


@pytest.mark.parametrize("mode_ids", [(1, 0, 20), (1, -5, 50)])
def test_transport_query_invalid_mode_id(mode_ids: tuple[int, ...]) -> None:
    with pytest.raises(InvalidQueryError):
        TransportQuery(distance_km=10, transport_mode_ids=mode_ids)


def test_transport_result_not_from_cache_and_expired() -> None:
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)

    assert result.from_cache is False
    assert result.is_stale is False


def test_transport_result_replace() -> None:
    result = replace(
        TransportResult(
            emissions=(),
            fetched_at=_FETCHED_AT,
            from_cache=True,
        )
    )

    assert result.from_cache is True
    assert result.is_stale is False
