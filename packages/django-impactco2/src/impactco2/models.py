from dataclasses import dataclass
from datetime import datetime

from impactco2.errors import InvalidQueryError

_MAX_DISTANCE = 5000
_MAX_OCCUPANCY = 9
_LANGUAGES = ("fr", "en", "es")


@dataclass(frozen=True)
class TransportQuery:
    distance_km: int
    transport_mode_ids: tuple[int, ...] = ()
    occupancy: int = 1
    language: str = "fr"
    include_construction: bool = False

    def __post_init__(self) -> None:
        if not 1 <= self.distance_km <= _MAX_DISTANCE:
            raise InvalidQueryError(
                f"The distance must be between 1 and {_MAX_DISTANCE} "
                f"km, value received: {self.distance_km}."
            )

        if not 1 <= self.occupancy <= _MAX_OCCUPANCY:
            raise InvalidQueryError(
                f"The occupancy must be between 1 and "
                f"{_MAX_OCCUPANCY}, value received: {self.occupancy}."
            )

        if self.language not in _LANGUAGES:
            raise InvalidQueryError(
                f"The language must be fr, en or es, value received: {self.language}."
            )

        for mode_id in self.transport_mode_ids:
            if mode_id < 1:
                raise InvalidQueryError(
                    f"The mode of transport identifier must be greater than "
                    f"or equal to 1, value received: {mode_id}."
                )


@dataclass(frozen=True)
class TransportEmission:
    mode_id: int
    label: str
    kg_co2e_per_person: float


@dataclass(frozen=True)
class TransportResult:
    emissions: tuple[TransportEmission, ...]
    fetched_at: datetime
    warning: str | None = None
    from_cache: bool = False
    is_stale: bool = False
