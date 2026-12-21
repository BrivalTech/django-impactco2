import re
from datetime import UTC, datetime

import pytest
from django.template import Context, Template
from django.utils import translation
from pytest_django.asserts import assertInHTML

from impactco2.models import TransportEmission, TransportResult

_FETCHED_AT = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)
_GENERATED_ID = re.compile(r'aria-labelledby="([0-9a-f]{8})-title"')


def _result(*emissions: TransportEmission) -> TransportResult:
    return TransportResult(emissions=emissions, fetched_at=_FETCHED_AT)


def _render_table(result: TransportResult) -> str:
    return Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )


def _render_chart(result: TransportResult, chart_id: str | None = "c1") -> str:
    return Template(
        "{% load impactco2 %}{% impactco2_chart result chart_id=chart_id %}"
    ).render(Context({"result": result, "chart_id": chart_id}))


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
    assert "<table" not in rendered


def test_template_table_escapes_labels() -> None:
    result = _result(
        TransportEmission(
            mode_id=2, label="<script>alert(1)</script>", kg_co2e_per_person=0.293
        )
    )

    rendered = _render_table(result)

    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered


def test_template_chart_structure() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.023),
        TransportEmission(mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1),
    )
    rendered = _render_chart(result)

    assert 'role="img"' in rendered
    assert 'aria-labelledby="c1-title"' in rendered
    assertInHTML(
        '<title id="c1-title">Carbon footprint per person, by transport mode</title>',
        rendered,
    )


def test_template_chart_each_emission_is_a_rect_tag() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.293),
        TransportEmission(mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1),
        TransportEmission(mode_id=7, label="Vélo mécanique", kg_co2e_per_person=0.017),
    )
    rendered = _render_chart(result)

    assert rendered.count("<rect") == 3


def test_template_chart_no_emissions_returns_no_svg() -> None:
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)
    rendered = _render_chart(result)

    assert "<svg" not in rendered


def test_template_chart_highest_value_has_max_length() -> None:
    result = _result(
        TransportEmission(mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1),
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.023),
    )
    rendered = _render_chart(result)

    assert 'width="300.0"' in rendered


def test_template_chat_attributes_are_not_localized() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.023),
        TransportEmission(mode_id=4, label="Voiture thermique", kg_co2e_per_person=1.1),
    )

    with translation.override("fr"):
        rendered = _render_chart(result)

    assert 'width="6.3"' in rendered
    assert 'width="6,3"' not in rendered
    assert "0,023" in rendered


def test_template_chart_generates_ujnique_ids() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.023),
    )

    first = _GENERATED_ID.search(_render_chart(result, chart_id=None))
    second = _GENERATED_ID.search(_render_chart(result, chart_id=None))

    assert first is not None
    assert second is not None
    assert first.group(1) != second.group(1)
