from django import template

from impactco2.models import TransportResult
from impactco2.presentation import (
    round_significant,
    significant_decimals,
    sort_by_emissions,
)

register = template.Library()


@register.inclusion_tag("impactco2/table.html")
def impactco2_table(result: TransportResult) -> dict[str, object]:
    """Build a table of transport results."""
    rows = [
        {
            "label": emission.label,
            "kg": round_significant(emission.kg_co2e_per_person),
            "decimals": significant_decimals(emission.kg_co2e_per_person),
        }
        for emission in sort_by_emissions(result.emissions)
    ]

    return {"rows": rows}
