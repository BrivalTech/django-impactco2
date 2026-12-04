from impactco2.errors import (
    APIRejectQueryError,
    APIUnavailableError,
    ImpactCO2Error,
    InvalidQueryError,
    UnexpectedResponseError,
)


def test_transport_errors_subclass() -> None:
    assert issubclass(InvalidQueryError, ImpactCO2Error)
    assert issubclass(APIUnavailableError, ImpactCO2Error)
    assert issubclass(APIRejectQueryError, ImpactCO2Error)
    assert issubclass(UnexpectedResponseError, ImpactCO2Error)
