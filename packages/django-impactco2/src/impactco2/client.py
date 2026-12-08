from datetime import UTC, datetime

import httpx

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


class ImpactCO2Client:
    def __init__(self, api_key: str | None = None) -> None:
        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
        self._http = httpx.Client(
            base_url=_BASE_URL,
            timeout=_TIMEOUT,
            headers=headers,
        )
        self._base_url = _BASE_URL
        self._timeout = _TIMEOUT

    def __repr__(self) -> str:
        """Return string representation of ImpactCO2Client."""
        return f"ImpactCO2Client(base_url={self._base_url!r},timeout={self._timeout!r})"

    def transport(self, query: TransportQuery) -> TransportResult:
        """Fetch transport emissions for the query from the Impact CO2 API."""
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

        try:
            response = self._http.get("/transport", params=params)
        except httpx.TransportError as exc:
            raise APIUnavailableError(f"Impact CO2 API is unreachable: {exc}") from exc

        if response.is_server_error:
            raise APIUnavailableError(
                f"Impact CO2 API returned a server error -"
                f" {response.status_code}: "
                f"{response.text[:_MAX_ERROR_TEXT]}"
            )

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
