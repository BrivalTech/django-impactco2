import dataclasses

import pytest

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
