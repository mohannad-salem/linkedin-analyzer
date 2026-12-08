from django.test import Client


def test_health_returns_200_without_signing_in(client: Client) -> None:
    response = client.get("/health/")
    assert response.status_code == 200


def test_health_only_answers_get(client: Client) -> None:
    assert client.post("/health/").status_code == 405
