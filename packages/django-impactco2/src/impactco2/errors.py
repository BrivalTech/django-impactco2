class ImpactCO2Error(Exception):
    """All errors raised by package module"""


class InvalidQueryError(ImpactCO2Error):
    """Error raised when fields are invalid"""


class APIUnavailableError(ImpactCO2Error):
    """Error raised when API returns code status in 5xx"""


class APIRejectQueryError(ImpactCO2Error):
    """Error raised when API returns code status in 4xx"""


class UnexpectedResponseError(ImpactCO2Error):
    """Error raised when API returns an unexpected response"""
