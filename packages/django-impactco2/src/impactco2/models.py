from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class TransportQuery:
    distance_km: int
    transport_mode_ids: tuple[int, ...] = ()
    occupancy: int = 1
    language: str = "fr"
    include_construction: bool = False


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
