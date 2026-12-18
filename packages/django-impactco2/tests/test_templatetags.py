from datetime import UTC, datetime

import pytest
from django.template import Context, Template
from django.utils import translation
from pytest_django.asserts import assertInHTML

from impactco2.models import TransportEmission, TransportResult

_FETCHED_AT = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def _result(*emissions: TransportEmission) -> TransportResult:
    return TransportResult(emissions=emissions, fetched_at=_FETCHED_AT)


def _render_table(result: TransportResult) -> str:
    return Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )


def test_template_table_html_structure() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.293),
        TransportEmission(
            mode_id=4, label="Voiture thermique", kg_co2e_per_person=11.293
        ),
    )
    rendered = _render_table(result)

    assertInHTML(
        "<caption>Carbon footprint per person, by transport mode</caption>", rendered
    )
    assertInHTML('<th scope="col">Transport mode</th>', rendered)


def test_template_table_sorted_result() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.293),
        TransportEmission(
            mode_id=4, label="Voiture thermique", kg_co2e_per_person=11.293
        ),
        TransportEmission(mode_id=7, label="Vélo mécanique", kg_co2e_per_person=0.017),
    )

    rendered = _render_table(result)

    assert rendered.index("TGV") < rendered.index("Voiture thermique")
    assert rendered.index("Vélo mécanique") < rendered.index("TGV")


def test_template_table_row_headers() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.293),
        TransportEmission(
            mode_id=4, label="Voiture thermique", kg_co2e_per_person=11.293
        ),
    )

    rendered = _render_table(result)

    assertInHTML('<th scope="row">TGV</th>', rendered)
    assertInHTML('<th scope="row">Voiture thermique</th>', rendered)


def test_template_table_emission_value_rounded() -> None:
    result = _result(
        TransportEmission(
            mode_id=2,
            label="TGV",
            kg_co2e_per_person=1.10557760055630,
        ),
    )

    rendered = _render_table(result)

    assertInHTML('<tr><th scope="row">TGV</th><td>1.1</td></tr>', rendered)


@pytest.mark.parametrize(
    ("value", "language", "expected"),
    [
        (0.023, "fr", "0,023"),
        (11.056, "en", "11"),
    ],
)
def test_template_table_emission_value_displayed(
    value: float,
    language: str,
    expected: str,
) -> None:
    result = _result(
        TransportEmission(
            mode_id=2,
            label="TGV",
            kg_co2e_per_person=value,
        ),
    )
    with translation.override(language):
        rendered = _render_table(result)

    assertInHTML('<tr><th scope="row">TGV</th><td>' + expected + "</td></tr>", rendered)


def test_template_table_formats_numbers_in_french() -> None:
    result = _result(
        TransportEmission(
            mode_id=2,
            label="TGV",
            kg_co2e_per_person=1.10557760055630,
        ),
    )

    with translation.override("fr"):
        rendered = _render_table(result)

    assertInHTML('<tr><th scope="row">TGV</th><td>1,1</td></tr>', rendered)


def test_template_table_no_emissions_returns_message() -> None:
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)

    rendered = _render_table(result)

    assertInHTML("<p>No emission data available</p>", rendered)
    assert "<table>" not in rendered


def test_template_table_escapes_labels() -> None:
    result = _result(
        TransportEmission(
            mode_id=2, label="<script>alert(1)</script>", kg_co2e_per_person=0.293
        )
    )

    rendered = _render_table(result)

    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
