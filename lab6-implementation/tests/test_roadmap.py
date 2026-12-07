"""Дорожная карта: состав пунктов, сроки и статусы."""

from __future__ import annotations

from datetime import date

from app.entity.enums import PointStatus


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
    assert [point["rule_code"] for point in body["points"]] == ["7.1", "10.3"]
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


def test_points_are_saved_and_replaced(container, api):
    api.put_anketa()
    api.roadmap()
    assert len(container.points.for_citizen("citizen-1")) == 1
    assert len(container.citizens.find().points) == 1
    api.roadmap()
    assert len(container.points.for_citizen("citizen-1")) == 1


def test_anketa_change_clears_stale_points(container, api):
    api.put_anketa()
    api.roadmap()
    assert len(container.citizens.find().points) == 1
    api.put_anketa(contract_kind="трудовой", contract_date="2026-11-05")
    assert container.citizens.find().points == []
    assert container.points.for_citizen("citizen-1") == []


def test_full_map_order(api):
    api.put_anketa(
        contract_kind="трудовой",
        contract_date="2026-11-05",
        rvp_number="РВП-001",
        rvp_issue_date="2026-12-01",
    )
    body = api.roadmap()
    assert [point["rule_code"] for point in body["points"]] == ["7.1", "7.2", "10.3"]
    assert [point["title"] for point in body["points"]] == [
        "Трудоустройство",
        "Уведомление МВД",
        "Регистрация по РВП",
    ]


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
