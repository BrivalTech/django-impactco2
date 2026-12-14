from dataclasses import replace
from datetime import UTC, datetime
from types import TracebackType
from typing import Self

import httpx

from impactco2.cache import InMemoryCache
from impactco2.errors import (
    APIRejectQueryError,
    APIUnavailableError,
    UnexpectedResponseError,
)
from impactco2.models import TransportQuery, TransportResult
from impactco2.parsing import parse_transport_response

_BASE_URL = "https://impactco2.fr/api/v1"
_TIMEOUT = httpx.Timeout(10.0, connect=3.0)
_MAX_ERROR_TEXT = 200
_MAX_ATTEMPTS = 2


class ImpactCO2Client:
    def __init__(
        self, api_key: str | None = None, cache: InMemoryCache | None = None
    ) -> None:
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._http = httpx.Client(
            base_url=_BASE_URL,
            timeout=_TIMEOUT,
            headers=headers,
        )
        self._base_url = _BASE_URL
        self._timeout = _TIMEOUT
        self._cache = cache if cache is not None else InMemoryCache()

    def __repr__(self) -> str:
        """Return string representation of ImpactCO2Client."""
        return (
            f"ImpactCO2Client(base_url={self._base_url!r}, timeout={self._timeout!r})"
        )

    def transport(self, query: TransportQuery) -> TransportResult:
        """Return transport emissions for the query, using the cache when possible."""
        cached = self._cache.get(query)
        if cached is not None and not cached.is_expired:
            return replace(cached.result, from_cache=True)

        try:
            result = self._fetch_transport(query)
        except APIUnavailableError:
            if cached is not None:
                return replace(cached.result, from_cache=True, is_stale=True)
            raise

        self._cache.set(query, result)

        return result

    def _fetch_transport(self, query: TransportQuery) -> TransportResult:
        """Call the Impact CO2 API for the query, without using the cache."""
        params: dict[str, str | int] = {
            "km": query.distance_km,
            "occupencyRate": query.occupancy,
            "includeConstruction": 1 if query.include_construction else 0,
            "language": query.language,
        }

        if query.transport_mode_ids:
            params["transports"] = ",".join(
                str(mode_id) for mode_id in query.transport_mode_ids
            )
        else:
            params["displayAll"] = 1

        response = self._get("/transport", params)

        if response.is_client_error:
            raise APIRejectQueryError(
                f"Impact CO2 API rejected the query - {response.status_code}: "
                f"{response.text[:_MAX_ERROR_TEXT]}"
            )

        try:
            data = response.json()
        except ValueError as exc:
            raise UnexpectedResponseError(
                f"Impact CO2 API response error: {exc}"
            ) from exc

        return parse_transport_response(data, datetime.now(UTC))

    def close(self) -> None:
        """Close the underlying HTTP connection."""
        self._http.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def _get(self, path: str, params: dict[str, str | int]) -> httpx.Response:
        """Send a GET request, retrying once on a network or server error."""
        for attempt in range(_MAX_ATTEMPTS):
            is_last_attempt = attempt == _MAX_ATTEMPTS - 1

            try:
                response = self._http.get(path, params=params)
            except httpx.TransportError as exc:
                if is_last_attempt:
                    raise APIUnavailableError(
                        f"Impact CO2 API is unreachable: {exc}"
                    ) from exc
                continue

            if response.is_server_error:
                if is_last_attempt:
                    raise APIUnavailableError(
                        f"Impact CO2 API returned a server error -"
                        f" {response.status_code}:"
                        f" {response.text[:_MAX_ERROR_TEXT]}"
                    )
                continue

            return response

        raise AssertionError("unreachable")
