import uuid

from django import template

from impactco2.models import TransportResult
from impactco2.presentation import (
    bar_lengths,
    round_significant,
    significant_decimals,
    sort_by_emissions,
)

register = template.Library()
_BAR_MAX_LENGTH = 300
_ROW_HEIGHT = 40
_VALUE_GAP = 6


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


@register.inclusion_tag("impactco2/chart.html")
def impactco2_chart(
    result: TransportResult, chart_id: str | None = None
) -> dict[str, object]:
    """Build a chart of transport results."""
    emissions = sort_by_emissions(result.emissions)
    lengths = bar_lengths(
        tuple(emission.kg_co2e_per_person for emission in emissions),
        max_length=_BAR_MAX_LENGTH,
    )
    bars = [
        {
            "label": emission.label,
            "kg": round_significant(emission.kg_co2e_per_person),
            "decimals": significant_decimals(emission.kg_co2e_per_person),
            "length": round(lengths[index], 1),
            "label_y": index * _ROW_HEIGHT + 14,
            "bar_y": index * _ROW_HEIGHT + 20,
            "value_y": index * _ROW_HEIGHT + 31,
            "value_x": round(lengths[index] + _VALUE_GAP, 1),
        }
        for index, emission in enumerate(emissions)
    ]

    if chart_id is None:
        chart_id = uuid.uuid4().hex[:8]

    return {"bars": bars, "chart_id": chart_id, "height": len(bars) * _ROW_HEIGHT}
