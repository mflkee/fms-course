"""Сервис дорожной карты: правила → сроки → пункты."""

from __future__ import annotations

from app.control.term_calculator import TermCalculator
from app.entity.clock import Clock
from app.entity.enums import PointStatus
from app.entity.map_point import MapPoint
from app.errors import DomainError
from app.repository.memory import CitizenRepository, PointRepository, RuleRepository


class RoadmapService:
    def __init__(
        self,
        citizens: CitizenRepository,
        rules: RuleRepository,
        points: PointRepository,
        calculator: TermCalculator,
        clock: Clock,
    ) -> None:
        self._citizens = citizens
        self._rules = rules
        self._points = points
        self._calculator = calculator
        self._clock = clock

    def build(self) -> list[MapPoint]:
        citizen = self._citizens.find()
        if citizen.patent is None:
            raise DomainError(
                "Сначала заполните анкету",
                code="ANKETA_REQUIRED",
                status_code=409,
            )

        today = self._clock.today()
        points: list[MapPoint] = []
        for rule in self._rules.rules_for(citizen):
            planned_date = self._calculator.planned_date(rule, citizen)
            status = rule.status(citizen, planned_date, today)
            days_left = (planned_date - today).days
            urgent = status in (PointStatus.IN_PROGRESS, PointStatus.EXPIRED) and days_left <= 7
            points.append(
                MapPoint(
                    rule_code=rule.code,
                    title=rule.title,
                    planned_date=planned_date,
                    text=rule.text(citizen, planned_date, status),
                    status=status,
                    days_left=days_left,
                    urgent=urgent,
                    rule_section=rule.section,
                )
            )

        citizen.points = points
        self._citizens.save(citizen)
        self._points.save(citizen.id, points)
        return points
