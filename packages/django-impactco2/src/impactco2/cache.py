import time
from collections.abc import Callable
from dataclasses import dataclass

from impactco2.models import TransportQuery, TransportResult

_DEFAULT_TTL_SECONDS = 24 * 60 * 60


@dataclass(frozen=True)
class CachedResult:
    result: TransportResult
    is_expired: bool


class InMemoryCache:
    def __init__(
        self,
        ttl_seconds: float = _DEFAULT_TTL_SECONDS,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._entries: dict[TransportQuery, tuple[TransportResult, float]] = {}

    def set(self, query: TransportQuery, result: TransportResult) -> None:
        """Store the result for the query, with the current time."""
        self._entries[query] = (result, self._clock())

    def get(self, query: TransportQuery) -> CachedResult | None:
        """Return the cached result for the query, flagged as expired after
        the TTL, or None if unknown."""
        entry = self._entries.get(query)
        if entry is None:
            return None

        result, stored_at = entry
        age = self._clock() - stored_at

        return CachedResult(result=result, is_expired=age > self._ttl_seconds)
