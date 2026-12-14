"""Дорожная карта: состав пунктов, сроки и статусы."""

from __future__ import annotations

from datetime import date

from fastapi.testclient import TestClient

from app.container import build_container
from app.entity.enums import BaseDate, Condition, DoneFact, PointStatus, TermUnit
from app.entity.rule import Rule, default_rules
from app.main import create_app
from tests.conftest import Api


def test_roadmap_requires_anketa(api):
    body = api.expect(api.client.get("/api/v1/roadmap"), 409)
    assert body["code"] == "ANKETA_REQUIRED"


def test_minimal_anketa_has_only_employment(api):
    api.put_anketa()
    body = api.roadmap()
    assert [point["rule_code"] for point in body["points"]] == ["7.1"]
    point = api.point(body, "7.1")
    assert point["planned_date"] == "2027-01-01"
    assert point["status"] == PointStatus.IN_PROGRESS.value
    assert point["days_left"] == 25
    assert point["urgent"] is False


def test_contract_adds_notification(api):
    api.put_anketa(contract_kind="трудовой", contract_date="2026-11-05")
    body = api.roadmap()
    assert [point["rule_code"] for point in body["points"]] == ["7.1", "7.2"]
    employment = api.point(body, "7.1")
    notification = api.point(body, "7.2")
    assert employment["status"] == PointStatus.DONE.value
    assert notification["status"] == PointStatus.IN_PROGRESS.value
    assert "Шаблон письма" in notification["text"]
    assert "трудовой от 05.11.2026" in notification["text"]


def test_rvp_adds_registration_with_working_days(api):
    api.put_anketa(
        rvp_number="РВП-001",
        rvp_issue_date="2026-12-01",
    )
    body = api.roadmap()
    assert {point["rule_code"] for point in body["points"]} == {"7.1", "10.3"}
    registration = api.point(body, "10.3")
    # 01.12 + 7 рабочих дней при празднике 08.12: 02, 03, 04, 07, 09, 10, 11.
    assert registration["planned_date"] == "2026-12-11"
    assert registration["status"] == PointStatus.IN_PROGRESS.value
    assert registration["days_left"] == 4
    assert registration["urgent"] is True
    assert "7 рабочих дней" in registration["text"]


def test_employment_done_on_time(api):
    api.put_anketa(contract_kind="ГПХ", contract_date="2026-12-01")
    point = api.point(api.roadmap(), "7.1")
    assert point["status"] == PointStatus.DONE.value
    assert "Трудоустройство выполнено" in point["text"]


def test_employment_done_late(api):
    api.put_anketa(
        issue_date="2026-09-01",
        contract_kind="трудовой",
        contract_date="2026-11-10",
    )
    point = api.point(api.roadmap(), "7.1")
    assert point["status"] == PointStatus.DONE_LATE.value
    assert point["days_left"] < 0
    assert "позже срока" in point["text"]


def test_employment_expired(api):
    api.put_anketa(issue_date="2026-09-01")
    point = api.point(api.roadmap(), "7.1")
    assert point["status"] == PointStatus.EXPIRED.value
    assert point["days_left"] < 0
    assert point["urgent"] is True
    assert "Срок истёк" in point["text"]


def test_notification_expired(api):
    api.put_anketa(
        issue_date="2026-09-01",
        contract_kind="трудовой",
        contract_date="2026-09-10",
    )
    point = api.point(api.roadmap(), "7.2")
    assert point["status"] == PointStatus.EXPIRED.value
    assert "Срок уведомления истёк" in point["text"]


def test_notification_is_never_done(api):
    api.put_anketa(contract_kind="трудовой", contract_date="2026-11-05")
    point = api.point(api.roadmap(), "7.2")
    assert point["status"] != PointStatus.DONE.value
    assert "не подтверждает отправку" in point["text"]


def test_rvp_registration_done(api):
    api.put_anketa(
        rvp_number="РВП-001",
        rvp_issue_date="2026-11-01",
        rvp_registration_date="2026-11-05",
    )
    point = api.point(api.roadmap(), "10.3")
    assert point["status"] == PointStatus.DONE.value
    assert "Регистрация выполнена" in point["text"]
    assert point["urgent"] is False


def test_rvp_registration_done_late(api):
    api.put_anketa(
        rvp_number="РВП-001",
        rvp_issue_date="2026-11-01",
        rvp_registration_date="2026-11-20",
    )
    point = api.point(api.roadmap(), "10.3")
    assert point["status"] == PointStatus.DONE_LATE.value
    assert "позже срока" in point["text"]


def test_rvp_registration_expired(api):
    api.put_anketa(
        rvp_number="РВП-001",
        rvp_issue_date="2026-11-20",
    )
    point = api.point(api.roadmap(), "10.3")
    assert point["status"] == PointStatus.EXPIRED.value
    assert "Срок регистрации истёк" in point["text"]


def test_map_is_rebuilt_and_not_stored(container, api, clock):
    """Карта производная: статусы считаются от сегодняшнего дня и не хранятся."""
    api.put_anketa()
    first = api.point(api.roadmap(), "7.1")
    assert container.citizens.find().points == []
    clock.set(date(2027, 1, 5))
    second = api.point(api.roadmap(), "7.1")
    assert first["status"] == PointStatus.IN_PROGRESS.value
    assert second["status"] == PointStatus.EXPIRED.value


def test_new_rule_is_a_catalog_record(clock, calendar):
    """Новый пункт на известных данных добавляется записью каталога, без кода."""
    extra = Rule(
        code="7.9",
        title="Проверочный пункт",
        condition=Condition.CONTRACT,
        term_value=30,
        term_unit=TermUnit.WORKING_DAYS,
        base=BaseDate.PATENT_ISSUE,
        done_fact=DoneFact.NONE,
        texts={
            PointStatus.IN_PROGRESS: "Сделать до {plan}. Договоры: {contracts}.",
            PointStatus.EXPIRED: "Срок истёк {plan}.",
        },
    )
    container = build_container(clock=clock, calendar=calendar, rules=[*default_rules(), extra])
    api = Api(TestClient(create_app(container)))
    api.put_anketa(contract_kind="ГПХ", contract_date="2026-11-05")
    point = api.point(api.roadmap(), "7.9")
    assert point["title"] == "Проверочный пункт"
    assert "ГПХ от 05.11.2026" in point["text"]


def test_map_is_sorted_by_planned_date(api):
    api.put_anketa(
        contract_kind="трудовой",
        contract_date="2026-11-05",
        rvp_number="РВП-001",
        rvp_issue_date="2026-12-01",
    )
    body = api.roadmap()
    # Пункты отсортированы по плановой дате: регистрация по РВП ближе всего.
    assert [point["title"] for point in body["points"]] == [
        "Регистрация по РВП",
        "Трудоустройство",
        "Уведомление МВД",
    ]
    dates = [point["planned_date"] for point in body["points"]]
    assert dates == sorted(dates)


def test_citizen_repository_returns_copy(container):
    from app.entity.patent import Patent

    citizen = container.citizens.find()
    citizen.patent = Patent(
        series="1",
        number="2",
        issue_date=date(2026, 11, 1),
        region="72",
        profession="Водитель",
    )
    container.citizens.save(citizen)

    first = container.citizens.find()
    first.patent = None
    second = container.citizens.find()
    assert second.patent is not None


def test_rule_repository_filters_by_anketa(container):
    from app.entity.citizen import Citizen
    from app.entity.patent import Patent

    empty = Citizen(id="empty")
    assert len(container.rules.rules_for(empty)) == 0
    with_patent = Citizen(
        id="with-patent",
        patent=Patent(
            series="1",
            number="2",
            issue_date=date(2026, 11, 1),
            region="72",
            profession="Водитель",
        ),
    )
    assert [rule.code for rule in container.rules.rules_for(with_patent)] == ["7.1"]
