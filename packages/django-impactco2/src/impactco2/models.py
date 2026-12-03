from ctypes.wintypes import LANGID
from dataclasses import dataclass
from datetime import datetime

from impactco2.errors import DistanceInvalidError, OccupancyInvalidError, \
    LanguageInvalidError, TransportModeIdInvalidError


_MAX_DISTANCE = 5000
_MAX_OCCUPANCY = 9
_LANGUAGES = ["fr", "en", "es"]

@dataclass(frozen=True)
class TransportQuery:
    distance_km: int
    transport_mode_ids: tuple[int, ...] = ()
    occupancy: int = 1
    language: str = "fr"
    include_construction: bool = False

    def __post_init__(self) -> None:
        if self.distance_km < 1 or self.distance_km > _MAX_DISTANCE:
            raise DistanceInvalidError(
                f"La distance doit être comprise entre 1 et {_MAX_DISTANCE} "
                f"km, valeur reçue : {self.distance_km};"
            )

        if self.occupancy < 1 or self.occupancy > _MAX_OCCUPANCY:
            raise OccupancyInvalidError(
                f"L'occupation doit être comprise entre 1 et "
                f"{_MAX_OCCUPANCY}, valeur reçue: {self.occupancy}."
            )

        if self.language not in _LANGUAGES:
            raise LanguageInvalidError(
                f"La langue n'est pas {_LANGUAGES}, valeur "
                f"reçue: {self.language}."
            )

        invalid_mode_id = 0
        if invalid_mode_id in self.transport_mode_ids:
            raise TransportModeIdInvalidError(
                f"l'identifiant de mode de transport doit être supérieur à 1, "
                f"valeur reçue: {self.transport_mode_ids[invalid_mode_id]}."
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
