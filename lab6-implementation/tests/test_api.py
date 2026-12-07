"""Служебные проверки API."""

from __future__ import annotations


def test_health(client):
    body = client.get("/health").json()
    assert body == {"status": "ok", "service": "fms-lab6", "version": "3.0.0"}


def test_openapi_has_two_operations(client):
    paths = client.get("/openapi.json").json()["paths"]
    assert "/api/v1/anketa" in paths
    assert "/api/v1/roadmap" in paths


def test_validation_error_has_details(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={"series": "72 26"},
        ),
        422,
    )
    assert body["code"] == "REQUEST_VALIDATION_ERROR"
    assert body["message"]
    assert body["details"]["errors"]


def test_unknown_contract_kind_is_rejected(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "contract_kind": "самозанятый",
                "contract_date": "2026-11-05",
            },
        ),
        422,
    )
    assert body["code"] == "REQUEST_VALIDATION_ERROR"


def test_roadmap_is_get_only(client):
    assert client.put("/api/v1/roadmap").status_code == 405
