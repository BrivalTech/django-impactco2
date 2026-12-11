from datetime import UTC, datetime

from impactco2.cache import InMemoryCache
from impactco2.models import TransportQuery, TransportResult

_FETCHED_AT = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def test_get_returns_expired_result_after_ttl() -> None:
    now = [1000.0]
    cache = InMemoryCache(clock=lambda: now[0])
    query = TransportQuery(distance_km=10)
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)

    cache.set(query, result)
    now[0] += 24 * 3600 + 1

    cached = cache.get(query)

    assert cached is not None
    assert cached.result == result
    assert cached.is_expired


def test_get_returns_none_for_unknown_query() -> None:
    cache = InMemoryCache()

    assert cache.get(TransportQuery(distance_km=10)) is None


def test_get_returns_unexpired_result() -> None:
    now = [1000.0]
    cache = InMemoryCache(clock=lambda: now[0])
    query = TransportQuery(distance_km=10)
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)

    cache.set(query, result)
    cached = cache.get(query)

    assert cached is not None
    assert not cached.is_expired
    assert cached.result == result


def test_get_returns_fresh_result_just_before_ttl() -> None:
    now = [1000.0]
    cache = InMemoryCache(clock=lambda: now[0])
    query = TransportQuery(distance_km=10)
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)

    cache.set(query, result)
    now[0] += 24 * 3600 - 1

    cached = cache.get(query)

    assert cached is not None
    assert cached.result == result
    assert not cached.is_expired


def test_equal_queries_share_cache_entry() -> None:
    cache = InMemoryCache()
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)

    cache.set(TransportQuery(distance_km=10), result)
    cached = cache.get(TransportQuery(distance_km=10))

    assert cached is not None
    assert cached.result == result


def test_different_queries_not_share_cache_entry() -> None:
    cache = InMemoryCache()
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)

    cache.set(TransportQuery(distance_km=10, occupancy=1), result)
    cached = cache.get(TransportQuery(distance_km=10, occupancy=2))

    assert cached is None
