"""Общие фикстуры: неподвижные часы, календарь и TestClient."""

from __future__ import annotations

from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.calendar.production import ProductionCalendar
from app.container import Container, build_container
from app.entity.clock import FixedClock
from app.main import create_app

TODAY = date(2026, 12, 7)
HOLIDAY = date(2026, 12, 8)


class Api:
    def __init__(self, client: TestClient) -> None:
        self.client = client

    @staticmethod
    def expect(response, *codes: int) -> dict:
        expected = codes or (200,)
        assert response.status_code in expected, (
            f"ожидался статус {expected}, получен {response.status_code}: {response.text}"
        )
        return response.json()

    def put_anketa(self, **overrides) -> dict:
        payload = {
            "series": "72 26",
            "number": "000001",
            "issue_date": "2026-11-01",
            "region": "72",
            "profession": "Водитель автомобиля",
        }
        payload.update(overrides)
        return self.expect(self.client.put("/api/v1/anketa", json=payload), 200)

    def roadmap(self) -> dict:
        return self.expect(self.client.get("/api/v1/roadmap"), 200)

    @staticmethod
    def point(response: dict, code: str) -> dict:
        for point in response["points"]:
            if point["rule_code"] == code:
                return point
        raise AssertionError(f"в карте нет пункта {code}: {response}")


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(TODAY)


@pytest.fixture
def calendar() -> ProductionCalendar:
    return ProductionCalendar(holidays=frozenset({HOLIDAY}))


@pytest.fixture
def container(clock: FixedClock, calendar: ProductionCalendar) -> Container:
    return build_container(clock=clock, calendar=calendar)


@pytest.fixture
def client(container: Container) -> TestClient:
    return TestClient(create_app(container))


@pytest.fixture
def api(client: TestClient) -> Api:
    return Api(client)
