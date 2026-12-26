from django.test import Client
from pytest_django.asserts import assertContains


def test_home_page_is_displayed(client: Client) -> None:
    response = client.get("/")

    assert response.status_code == 200


def test_home_page_in_french(client: Client) -> None:
    response = client.get("/")
    assertContains(response, 'lang="fr"')


def test_home_page_skip_link(client: Client) -> None:
    response = client.get("/")
    assertContains(response, '<a class="skip-link" href="#main"')
