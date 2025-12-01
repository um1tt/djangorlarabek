from rest_framework import status
import pytest

pytestmark = pytest.mark.django_db


def test_token_obtain(client, user):
    r = client.post("/api/token/", {
        "username": "testuser",
        "password": "pass1234"
    })

    assert r.status_code == 200
    assert "access" in r.json()
    assert "refresh" in r.json()


def test_token_obtain_bad(client):
    r = client.post("/api/token/", {
        "username": "wrong",
        "password": "wrong"
    })
    assert r.status_code in (400, 401)



def test_token_refresh(client, user):
    r = client.post("/api/token/", {
        "username": "testuser",
        "password": "pass1234"
    })

    refresh = r.json()["refresh"]

    r2 = client.post("/api/token/refresh/", {
        "refresh": refresh
    })

    assert r2.status_code == 200
    assert "access" in r2.json()
