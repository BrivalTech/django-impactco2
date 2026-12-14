import httpx
import pytest
import respx

from impactco2.cache import InMemoryCache
from impactco2.client import ImpactCO2Client
from impactco2.errors import (
    APIRejectQueryError,
    APIUnavailableError,
    UnexpectedResponseError,
)
from impactco2.models import TransportQuery

_URL = "https://impactco2.fr/api/v1/transport"


def test_transport_returns_emissions(
    respx_mock: respx.MockRouter, transport_100km_occupancy2_construction: object
) -> None:
    respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json=transport_100km_occupancy2_construction)
    )

    client = ImpactCO2Client()
    result = client.transport(TransportQuery(distance_km=100))

    assert len(result.emissions) == 3


def test_transport_sends_display_all_without_modes(
    respx_mock: respx.MockRouter,
) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    client = ImpactCO2Client()
    client.transport(
        TransportQuery(
            distance_km=10,
            transport_mode_ids=(),
            occupancy=2,
            include_construction=False,
        )
    )

    request = route.calls.last.request

    assert request.url.params["km"] == "10"
    assert request.url.params["displayAll"] == "1"
    assert request.url.params["occupencyRate"] == "2"
    assert request.url.params["includeConstruction"] == "0"
    assert "transports" not in request.url.params


def test_transport_sends_selected_modes(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    client = ImpactCO2Client()
    client.transport(
        TransportQuery(
            distance_km=100,
            transport_mode_ids=(2, 4),
            occupancy=2,
            include_construction=True,
        )
    )

    request = route.calls.last.request

    assert request.url.params["km"] == "100"
    assert request.url.params["transports"] == "2,4"
    assert request.url.params["occupencyRate"] == "2"
    assert request.url.params["includeConstruction"] == "1"
    assert "displayAll" not in request.url.params


def test_transport_sends_api_key(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    client = ImpactCO2Client(api_key="test_api_key")
    client.transport(TransportQuery(distance_km=100))

    request = route.calls.last.request
    assert request.headers["Authorization"] == "Bearer test_api_key"


def test_transport_without_api_key_sends_no_authorization(
    respx_mock: respx.MockRouter,
) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    client = ImpactCO2Client()
    client.transport(TransportQuery(distance_km=10))

    request = route.calls.last.request
    assert "Authorization" not in request.headers


@pytest.mark.parametrize(
    ("status", "expected_error", "expected_call"),
    [(503, APIUnavailableError, 2), (400, APIRejectQueryError, 1)],
)
def test_transport_http_errors(
    respx_mock: respx.MockRouter,
    status: int,
    expected_error: type[Exception],
    expected_call: int,
) -> None:
    route = respx_mock.get(_URL).mock(return_value=httpx.Response(status))

    client = ImpactCO2Client()

    with pytest.raises(expected_error):
        client.transport(TransportQuery(distance_km=10))

    assert route.call_count == expected_call


@pytest.mark.parametrize(
    "network_error",
    [
        httpx.ConnectTimeout("timeout"),
        httpx.ConnectError("connection refused"),
    ],
)
def test_transport_network_errors(
    respx_mock: respx.MockRouter, network_error: Exception
) -> None:
    route = respx_mock.get(_URL).mock(side_effect=network_error)

    client = ImpactCO2Client()

    with pytest.raises(APIUnavailableError):
        client.transport(TransportQuery(distance_km=10))

    assert route.call_count == 2


def test_transport_non_json_response_raises(respx_mock: respx.MockRouter) -> None:
    respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, text="<HTML>Update</HTML>")
    )

    client = ImpactCO2Client()

    with pytest.raises(UnexpectedResponseError):
        client.transport(TransportQuery(distance_km=10))


def test_transport_success_calls_api_once(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    client = ImpactCO2Client()
    client.transport(TransportQuery(distance_km=10))

    assert route.call_count == 1


@pytest.mark.parametrize(
    "first_response",
    [httpx.ConnectTimeout("timeout"), httpx.Response(503)],
)
def test_transport_retries_once_then_succeeds(
    respx_mock: respx.MockRouter, first_response: httpx.Response | Exception
) -> None:
    route = respx_mock.get(_URL).mock(
        side_effect=[first_response, httpx.Response(200, json={"data": []})]
    )

    client = ImpactCO2Client()
    client.transport(TransportQuery(distance_km=10))

    assert route.call_count == 2


def test_client_closes_on_with_exit(respx_mock: respx.MockRouter) -> None:
    respx_mock.get(_URL).mock(return_value=httpx.Response(200, json={"data": []}))

    with ImpactCO2Client() as client:
        client.transport(TransportQuery(distance_km=120))
        assert not client._http.is_closed

    assert client._http.is_closed


def test_client_closes_on_with_exit_after_error(respx_mock: respx.MockRouter) -> None:
    respx_mock.get(_URL).mock(return_value=httpx.Response(400))

    with pytest.raises(APIRejectQueryError):
        with ImpactCO2Client() as client:
            client.transport(TransportQuery(distance_km=10))

    assert client._http.is_closed


def test_client_close() -> None:
    client = ImpactCO2Client()

    client.close()

    assert client._http.is_closed


def test_transport_same_query_uses_cache(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    client = ImpactCO2Client()
    first = client.transport(TransportQuery(distance_km=10))
    second = client.transport(TransportQuery(distance_km=10))

    assert route.call_count == 1
    assert first.from_cache is False
    assert second.from_cache is True


def test_transport_different_queries_call_api(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )

    client = ImpactCO2Client()
    client.transport(TransportQuery(distance_km=10))
    client.transport(TransportQuery(distance_km=20))

    assert route.call_count == 2


def test_transport_expired_cache_calls_api_again(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.get(_URL).mock(
        return_value=httpx.Response(200, json={"data": []})
    )
    now = [1000.0]
    client = ImpactCO2Client(cache=InMemoryCache(clock=lambda: now[0]))
    client.transport(TransportQuery(distance_km=10))

    now[0] += 24 * 3600 + 1
    second = client.transport(TransportQuery(distance_km=10))

    assert route.call_count == 2
    assert second.from_cache is False


def test_transport_serves_stale_result_when_api_unavailable(
    respx_mock: respx.MockRouter,
) -> None:
    route = respx_mock.get(_URL).mock(
        side_effect=[
            httpx.Response(200, json={"data": []}),
            httpx.Response(503),
            httpx.Response(503),
        ]
    )

    now = [1000.0]
    client = ImpactCO2Client(cache=InMemoryCache(clock=lambda: now[0]))
    first = client.transport(TransportQuery(distance_km=10))

    now[0] += 24 * 3600 + 1
    second = client.transport(TransportQuery(distance_km=10))

    assert second.from_cache is True
    assert second.is_stale is True
    assert second.fetched_at == first.fetched_at
    assert route.call_count == 3


def test_transport_does_not_serve_stale_result_on_rejected_query(
    respx_mock: respx.MockRouter,
) -> None:
    route = respx_mock.get(_URL).mock(
        side_effect=[
            httpx.Response(200, json={"data": []}),
            httpx.Response(400),
        ]
    )

    now = [1000.0]
    client = ImpactCO2Client(cache=InMemoryCache(clock=lambda: now[0]))
    client.transport(TransportQuery(distance_km=10))

    now[0] += 24 * 3600 + 1

    with pytest.raises(APIRejectQueryError):
        client.transport(TransportQuery(distance_km=10))

    assert route.call_count == 2


def test_transport_errors_are_not_cached(respx_mock: respx.MockRouter) -> None:
    route = respx_mock.get(_URL).mock(
        side_effect=[
            httpx.Response(503),
            httpx.Response(503),
            httpx.Response(200, json={"data": []}),
        ]
    )

    client = ImpactCO2Client(cache=InMemoryCache())

    with pytest.raises(APIUnavailableError):
        client.transport(TransportQuery(distance_km=10))

    second = client.transport(TransportQuery(distance_km=10))

    assert route.call_count == 3
    assert second.from_cache is False
