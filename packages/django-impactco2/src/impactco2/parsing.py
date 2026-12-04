from datetime import datetime

from impactco2.errors import UnexpectedResponseError
from impactco2.models import TransportResult, TransportEmission


def parse_transport_response(data: object, fetched_at: datetime) -> TransportResult:
    if not isinstance(data, dict):
        raise UnexpectedResponseError("JSON object is expected")
    emissions = ()
    for element in data:
        mode_id = data.get("id")
        if not isinstance(mode_id, int):
            raise UnexpectedResponseError("Id is not an integer")
        label = data.get("name")
        if not isinstance(label, str):
            raise UnexpectedResponseError("Label is not a string")
        kg_co2e_per_person = data.get("value")
        if not isinstance(kg_co2e_per_person, float|int):
            raise UnexpectedResponseError("Value is not an integer or a float")

        emissions.push(TransportEmission(
            mode_id = mode_id,
            label = label,
            kg_co2e_per_person = kg_co2e_per_person
        ))

    warning = ""
    if data.get("warning"):
        warning = data.get("warning")
        if not isinstance(warning, str):
            raise UnexpectedResponseError("Warning is not a string")

    return {
        "transport_emissions": emissions,
        "fetched_at": fetched_at,
        "warning": warning,
    }



