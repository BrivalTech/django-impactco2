import math

from impactco2.models import TransportEmission


def sort_by_emissions(
    emissions: tuple[TransportEmission, ...],
) -> tuple[TransportEmission, ...]:
    """Sort transport emissions from lowest to highest"""
    return tuple(sorted(emissions, key=lambda emission: emission.kg_co2e_per_person))


def round_significant(value: float, digits: int = 2) -> float:
    """Round value to the given number of significant digits."""
    if value == 0:
        return 0.0

    exponent = math.floor(math.log10(abs(value)))
    number_of_digits = digits - 1 - exponent

    return round(value, number_of_digits)


def emissions_ratio(higher: float, lower: float) -> float | None:
    """Return how many times higher emits more than lower, or None if lower is zero."""
    if lower == 0.0:
        return None

    ratio = higher / lower

    return ratio


def significant_decimals(value: float, digits: int = 2) -> int:
    """Return the number of decimals to display for the given significant digits."""
    if value == 0:
        return 0

    return max(0, digits - 1 - math.floor(math.log10(abs(value))))


def bar_lengths(values: tuple[float, ...], max_length: float) -> tuple[float, ...]:
    """Return the length of each bar, proportional to its value."""
    highest_value = max(values, default=0.0)
    if highest_value == 0.0:
        return tuple(0.0 for _ in values)

    return tuple(value / highest_value * max_length for value in values)


def extremes(
    emissions: tuple[TransportEmission, ...],
) -> tuple[TransportEmission, TransportEmission] | None:
    """Return the lowest and highest emissions, or None if there is nothing
    to compare."""
    if len(emissions) < 2:
        return None

    sorted_emissions = sort_by_emissions(emissions)
    lowest = sorted_emissions[0]
    highest = sorted_emissions[-1]

    if lowest.kg_co2e_per_person == highest.kg_co2e_per_person:
        return None

    return (lowest, highest)
