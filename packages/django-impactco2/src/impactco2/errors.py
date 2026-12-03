class TransportError(Exception):
    """All errors raised by transport module"""


class DistanceInvalidError(TransportError):
    """Error raised when distance is invalid"""


class OccupancyInvalidError(TransportError):
    """Error raised when occupancy is invalid"""


class LanguageInvalidError(TransportError):
    """Error raised when language is invalid"""


class TransportModeIdInvalidError(TransportError):
    """Error raised when transport mode id is invalid"""
