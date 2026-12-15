from django.template import Context, Template


def test_library_loads() -> None:
    rendered = Template("{% load impactco2 %}ok").render(Context())

    assert rendered == "ok"
