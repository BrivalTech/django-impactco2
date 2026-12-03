import pytest

from impactco2.errors import DistanceInvalidError, TransportError, \
    OccupancyInvalidError, LanguageInvalidError, TransportModeIdInvalidError


def test_transport_errors_subclass() -> None:
    assert issubclass(DistanceInvalidError, TransportError)
    assert issubclass(OccupancyInvalidError, TransportError)
    assert issubclass(LanguageInvalidError, TransportError)
    assert issubclass(TransportModeIdInvalidError, TransportError)
