"""The shop works the same in both builds: you can browse, sign up and order."""

import pytest

from glasshouse import create_app


@pytest.fixture(params=["breakable", "fixed"])
def client(request, tmp_path):
    app = create_app(request.param, tmp_path / request.param)
    app.config["WTF"] = request.param
    return app.test_client()


def _csrf(client):
    with client.session_transaction() as s:
        return s["csrf"]


def test_pages_load(client):
    for path in ["/", "/?q=aloe", "/plants/1", "/guides", "/basket", "/login", "/signup"]:
        assert client.get(path).status_code == 200


def test_unknown_plant_is_404(client):
    assert client.get("/plants/999").status_code == 404


def test_signup_then_order(client):
    client.get("/signup")
    r = client.post("/signup", data={"csrf_token": _csrf(client), "name": "Buyer",
                                     "email": "buyer@test.local", "password": "terracotta-pot-1"})
    assert r.status_code == 302
    client.post("/basket", data={"csrf_token": _csrf(client), "product_id": "1", "quantity": "2"})
    r = client.post("/checkout", data={"csrf_token": _csrf(client), "address": "1 Test Rd"})
    assert r.status_code == 302 and r.headers["Location"].startswith("/orders/")
