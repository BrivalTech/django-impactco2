from datetime import datetime

from impactco2.errors import UnexpectedResponseError
from impactco2.models import TransportEmission, TransportResult


def parse_transport_response(data: object, fetched_at: datetime) -> TransportResult:
    if not isinstance(data, dict):
        raise UnexpectedResponseError("JSON object is expected, received {"
                                      "data!r}")

    items = data.get("data")
    if not isinstance(items, list):
        raise UnexpectedResponseError("Response data is not a list, received {item!r}")

    emissions: list[TransportEmission] = []
    for item in items:
        if not isinstance(item, dict):
            raise UnexpectedResponseError(f"An object is expected, received {item!r}")
        mode_id = item.get("id")
        if not isinstance(mode_id, int) or isinstance(mode_id, bool):
            raise UnexpectedResponseError(
                f"'id' must be an integer, received {mode_id!r}"
            )
        label = item.get("name")
        if not isinstance(label, str):
            raise UnexpectedResponseError(
                f"'name' must be a string, received {label!r}"
            )
        kg_co2e_per_person = item.get("value")
        if not isinstance(kg_co2e_per_person, float | int) or isinstance(
            kg_co2e_per_person, bool
        ):
            raise UnexpectedResponseError(
                f"'value' must be a number, received {kg_co2e_per_person!r}"
            )

        emissions.append(
            TransportEmission(
                mode_id=mode_id,
                label=label,
                kg_co2e_per_person=float(kg_co2e_per_person),
            )
        )

    warning = data.get("warning")
    if warning is not None and not isinstance(warning, str):
        raise UnexpectedResponseError("Warning is not a string, received {"
                                      "warning!r}")

    return TransportResult(
        emissions=tuple(emissions),
        fetched_at=fetched_at,
        warning=warning,
    )
