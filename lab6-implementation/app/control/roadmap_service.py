"""Сервис дорожной карты: правила → сроки → пункты."""

from __future__ import annotations

from app.control.term_calculator import TermCalculator
from app.entity.clock import Clock
from app.entity.map_point import MapPoint
from app.errors import DomainError
from app.repository.memory import CitizenRepository, RuleRepository


class RoadmapService:
    def __init__(
        self,
        citizens: CitizenRepository,
        rules: RuleRepository,
        calculator: TermCalculator,
        clock: Clock,
    ) -> None:
        self._citizens = citizens
        self._rules = rules
        self._calculator = calculator
        self._clock = clock

    def build(self) -> list[MapPoint]:
        """Построить карту заново: статусы зависят от сегодняшнего дня и не хранятся."""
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
            done = citizen.done_date(rule.done_fact)
            status = rule.status(done, planned_date, today)
            points.append(
                MapPoint.create(
                    rule_code=rule.code,
                    title=rule.title,
                    planned_date=planned_date,
                    text=rule.text(citizen, planned_date, status, done),
                    status=status,
                    today=today,
                )
            )
        points = self._sort_by_date(points)
        citizen.set_map(points)
        return points

    @staticmethod
    def _sort_by_date(points: list[MapPoint]) -> list[MapPoint]:
        """Порядок пунктов выводится из сроков: ближайший срок первым."""
        return sorted(points, key=lambda point: point.planned_date)
