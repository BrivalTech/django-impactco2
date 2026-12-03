class ImpactCO2tError(Exception):
    """All errors raised by transport module"""


class TransportQueryError(ImpactCO2tError):
    """Error raised when distance is invalid"""


class APIServerError(ImpactCO2tError):
    """Error raised when API returns code status in 5xx"""


class APIRejectQueryError(ImpactCO2tError):
    """Error raised when API returns code status in 4xx"""


class APIContractError(ImpactCO2tError):
    """Error raised when API returns contract error code"""
