import pytest

from impactco2.models import TransportEmission
from impactco2.presentation import (
    bar_lengths,
    emissions_ratio,
    extremes,
    round_significant,
    significant_decimals,
    sort_by_emissions,
)

_BAR_MAX_LENGTH = 300


def test_emissions_sorted_with_different_values() -> None:
    train = TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.023)
    car = TransportEmission(
        mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1
    )
    bike = TransportEmission(mode_id=7, label="Vélo mécanique", kg_co2e_per_person=0.0)

    sorted_emissions = sort_by_emissions((train, car, bike))

    assert sorted_emissions == (bike, train, car)


def test_emissions_sorted_with_same_values() -> None:
    car = TransportEmission(
        mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1
    )
    electric_car = TransportEmission(
        mode_id=5, label="Voiture électrique", kg_co2e_per_person=1.1
    )

    sorted_emissions = sort_by_emissions((electric_car, car))

    assert sorted_emissions == (electric_car, car)


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1.1056, 1.1),
        (0.02297, 0.023),
        (11.056, 11.0),
        (0.0, 0.0),
        (7.112670611477167, 7.1),
    ],
)
def test_presentation_return_rounded_emissions(value: float, expected: float) -> None:
    rounded_emissions = round_significant(value)

    assert rounded_emissions == pytest.approx(expected)


def test_presentation_ratio() -> None:
    value_high = 1.1
    value_low = 0.023

    assert emissions_ratio(value_high, value_low) == pytest.approx(47.8, rel=1e-2)


def test_presentation_ratio_divided_by_zero_returns_none() -> None:
    value_high = 1.1
    value_low = 0.0

    assert emissions_ratio(value_high, value_low) is None


@pytest.mark.parametrize(
    ("value", "expected"), [(0.023, 3), (1.1, 1), (11.0, 0), (123.4, 0), (0.0, 0)]
)
def test_presentation_significant_decimals(value: float, expected: int) -> None:
    decimals = significant_decimals(value)

    assert decimals == expected


def test_bar_lengths_highest_value_gets_max_length() -> None:
    values = (0.12, 11.0, 1.1)
    lengths = bar_lengths(values=values, max_length=_BAR_MAX_LENGTH)

    assert lengths[1] == _BAR_MAX_LENGTH


def test_bar_lengths_are_proportional() -> None:
    lengths = bar_lengths(values=(0.023, 1.1), max_length=_BAR_MAX_LENGTH)

    assert lengths == pytest.approx((6.27, 300.0), rel=1e-2)


def test_bar_lengths_all_zero_values() -> None:
    values = (0.0, 0.0)
    lengths = bar_lengths(values=values, max_length=_BAR_MAX_LENGTH)

    assert lengths == (0.0, 0.0)
    assert bar_lengths(values=(), max_length=_BAR_MAX_LENGTH) == ()


def test_extremes_no_emissions_or_less_than_two_returns_none() -> None:
    assert extremes(()) is None

    train = TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.023)

    assert extremes((train,)) is None


def test_extremes_returns_lowest_and_highest() -> None:
    train = TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.023)
    car = TransportEmission(
        mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1
    )
    bike = TransportEmission(mode_id=7, label="Vélo mécanique", kg_co2e_per_person=0.0)

    emissions = (car, bike, train)

    assert extremes(emissions) == (bike, car)


def test_extremes_equality_emissions_returns_none() -> None:
    car = TransportEmission(
        mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1
    )
    electric_car = TransportEmission(
        mode_id=5, label="Voiture électrique", kg_co2e_per_person=1.1
    )
    emissions = (car, electric_car)

    assert extremes(emissions) is None
