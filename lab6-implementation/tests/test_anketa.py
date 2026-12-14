"""Сохранение анкеты: обязательные поля, пары и согласованность дат."""

from __future__ import annotations

import pytest


def test_minimal_anketa_is_saved(api):
    body = api.put_anketa()
    assert body["message"] == "Анкета сохранена"
    assert body["patent_series"] == "72 26"
    assert body["has_contract"] is False
    assert body["has_rvp"] is False


def test_full_anketa_reports_contract_and_rvp(api):
    body = api.put_anketa(
        contract_kind="трудовой",
        contract_date="2026-11-05",
        rvp_number="РВП-001",
        rvp_issue_date="2026-12-01",
        rvp_registration_date="2026-12-03",
    )
    assert body["has_contract"] is True
    assert body["has_rvp"] is True


def test_repeated_save_updates_anketa(api):
    api.put_anketa()
    api.put_anketa(
        contract_kind="ГПХ",
        contract_date="2026-11-10",
        rvp_number="РВП-002",
        rvp_issue_date="2026-12-01",
    )
    body = api.roadmap()
    assert {point["rule_code"] for point in body["points"]} == {"7.1", "7.2", "10.3"}


def test_repeated_save_without_contract_removes_it(api):
    api.put_anketa(contract_kind="трудовой", contract_date="2026-11-05")
    api.put_anketa()
    body = api.roadmap()
    assert [point["rule_code"] for point in body["points"]] == ["7.1"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("series", ""),
        ("number", ""),
        ("region", ""),
        ("profession", ""),
    ],
)
def test_required_field_is_rejected(api, field, value):
    payload = {
        "series": "72 26",
        "number": "000001",
        "issue_date": "2026-11-01",
        "region": "72",
        "profession": "Водитель",
    }
    payload[field] = value
    body = api.expect(api.client.put("/api/v1/anketa", json=payload), 422)
    assert body["code"] == "REQUEST_VALIDATION_ERROR"


def test_contract_kind_requires_date(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "contract_kind": "трудовой",
            },
        ),
        422,
    )
    assert body["code"] == "CONTRACT_PAIR_REQUIRED"
    assert body["field"] == "contract_kind"


def test_contract_date_requires_kind(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "contract_date": "2026-11-05",
            },
        ),
        422,
    )
    assert body["code"] == "CONTRACT_PAIR_REQUIRED"
    assert body["field"] == "contract_date"


def test_patent_date_cannot_be_in_future(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-12-08",
                "region": "72",
                "profession": "Водитель",
            },
        ),
        422,
    )
    assert body["code"] == "DATE_IN_FUTURE"
    assert body["field"] == "issue_date"


def test_contract_date_cannot_be_in_future(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "contract_kind": "трудовой",
                "contract_date": "2026-12-08",
            },
        ),
        422,
    )
    assert body["code"] == "DATE_IN_FUTURE"
    assert body["field"] == "contract_date"


def test_contract_cannot_be_before_patent(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "contract_kind": "трудовой",
                "contract_date": "2026-10-01",
            },
        ),
        422,
    )
    assert body["code"] == "CONTRACT_BEFORE_PATENT"


def test_rvp_number_requires_issue_date(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "rvp_number": "РВП-001",
            },
        ),
        422,
    )
    assert body["code"] == "RVP_PAIR_REQUIRED"
    assert body["field"] == "rvp_number"


def test_rvp_issue_date_requires_number(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "rvp_issue_date": "2026-12-01",
            },
        ),
        422,
    )
    assert body["code"] == "RVP_PAIR_REQUIRED"
    assert body["field"] == "rvp_issue_date"


def test_registration_without_rvp_is_rejected(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "rvp_registration_date": "2026-12-03",
            },
        ),
        422,
    )
    assert body["code"] == "RVP_REQUIRED"


def test_registration_cannot_be_before_rvp_issue(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "rvp_number": "РВП-001",
                "rvp_issue_date": "2026-12-01",
                "rvp_registration_date": "2026-11-30",
            },
        ),
        422,
    )
    assert body["code"] == "RVP_REGISTRATION_BEFORE_ISSUE"


def test_rvp_issue_date_cannot_be_in_future(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "rvp_number": "РВП-001",
                "rvp_issue_date": "2026-12-08",
            },
        ),
        422,
    )
    assert body["code"] == "DATE_IN_FUTURE"
    assert body["field"] == "rvp_issue_date"


def test_extra_field_is_rejected(api):
    body = api.expect(
        api.client.put(
            "/api/v1/anketa",
            json={
                "series": "72 26",
                "number": "000001",
                "issue_date": "2026-11-01",
                "region": "72",
                "profession": "Водитель",
                "unexpected": "поле",
            },
        ),
        422,
    )
    assert body["code"] == "REQUEST_VALIDATION_ERROR"


def test_resave_updates_parts_instead_of_creating_new():
    """Лаб. 3, альтернативы 1.3 и 1.4: повторное сохранение обновляет атрибуты."""
    from datetime import date

    from app.entity.anketa import AnketaData
    from app.entity.citizen import Citizen
    from app.entity.enums import ContractKind

    base = {
        "series": "72 26",
        "number": "000001",
        "issue_date": date(2026, 11, 1),
        "region": "72",
        "profession": "Водитель автомобиля",
        "contract_kind": ContractKind.EMPLOYMENT,
        "contract_date": date(2026, 11, 5),
        "rvp_number": "РВП-001",
        "rvp_issue_date": date(2026, 12, 1),
    }
    citizen = Citizen(id="c")
    citizen.update_anketa(AnketaData(**base))
    patent, rvp = citizen.patent, citizen.rvp
    contract = patent.contracts[0]

    citizen.update_anketa(
        AnketaData(
            **{
                **base,
                "contract_kind": ContractKind.CIVIL,
                "rvp_registration_date": date(2026, 12, 4),
            }
        )
    )
    assert citizen.patent is patent
    assert citizen.rvp is rvp and rvp.registration_date == date(2026, 12, 4)
    assert patent.contracts == [contract] and contract.kind is ContractKind.CIVIL
