class ImpactCO2Error(Exception):
    """Base class for all errors raised by the package."""


class InvalidQueryError(ImpactCO2Error):
    """Error raised when fields are invalid"""


class APIUnavailableError(ImpactCO2Error):
    """Error raised when API returns code status in 5xx", connexion error
    and timeout"""


class APIRejectQueryError(ImpactCO2Error):
    """Error raised when API returns code status in 4xx"""


class UnexpectedResponseError(ImpactCO2Error):
    """Error raised when API returns an unexpected response"""
