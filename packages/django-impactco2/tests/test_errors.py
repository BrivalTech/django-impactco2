from impactco2.errors import ImpactCO2tError, TransportQueryError


def test_transport_errors_subclass() -> None:
    assert issubclass(TransportQueryError, ImpactCO2tError)
