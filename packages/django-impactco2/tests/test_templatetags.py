from datetime import UTC, datetime

from django.template import Context, Template
from django.utils import translation
from pytest_django.asserts import assertInHTML

from impactco2.models import TransportEmission, TransportResult

_FETCHED_AT = datetime(2026, 11, 30, 12, 0, tzinfo=UTC)


def _result(*emissions: TransportEmission) -> TransportResult:
    return TransportResult(emissions=emissions, fetched_at=_FETCHED_AT)


def test_template_table_html_structure() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.293),
        TransportEmission(
            mode_id=4, label="Voiture thermique", kg_co2e_per_person=11.293
        ),
    )
    rendered = Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )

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
    rendered = Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )

    assert rendered.index("TGV") < rendered.index("Voiture thermique")
    assert rendered.index("Vélo mécanique") < rendered.index("TGV")


def test_template_table_row_headers() -> None:
    result = _result(
        TransportEmission(mode_id=2, label="TGV", kg_co2e_per_person=0.293),
        TransportEmission(
            mode_id=4, label="Voiture thermique", kg_co2e_per_person=11.293
        ),
    )
    rendered = Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )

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
    rendered = Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )

    assertInHTML('<tr><th scope="row">TGV</th><td>1.1</td></tr>', rendered)


def test_template_table_emission_value_translated() -> None:
    result = _result(
        TransportEmission(
            mode_id=2,
            label="TGV",
            kg_co2e_per_person=1.10557760055630,
        ),
    )

    with translation.override("fr"):
        rendered = Template("{% load impactco2 %}{% impactco2_table result %}").render(
            Context({"result": result})
        )

    assertInHTML('<tr><th scope="row">TGV</th><td>1,1</td></tr>', rendered)


def test_template_table_no_emissions_return_no_table() -> None:
    result = TransportResult(emissions=(), fetched_at=_FETCHED_AT)
    rendered = Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )

    assertInHTML("<p>No emission data available</p>", rendered)


# La sécurité : une émission dont le libellé vaut "<script>alert(1)</script>"
# ne doit pas apparaître telle quelle dans le HTML. Django échappe
# automatiquement les variables : vérifiez que "<script>" n'est pas dans le
# rendu, et que "&lt;script&gt;" y est. Les libellés viennent d'une API
# externe : on ne leur fait pas confiance, comme pour la validation.
def test_template_table_return_error() -> None:
    result = _result(
        TransportEmission(
            mode_id=2, label="<script>alert(1)</script>", kg_co2e_per_person=0.293
        )
    )
    rendered = Template("{% load impactco2 %}{% impactco2_table result %}").render(
        Context({"result": result})
    )

    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
