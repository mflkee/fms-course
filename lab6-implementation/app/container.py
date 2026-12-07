"""Сборка зависимостей приложения.

Единственное место, где слои соединяются. Сервисы получают репозитории,
календарь и часы через конструктор; замена in-memory хранилища на БД или
тестового календаря на производственный делается здесь.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.calendar.base import Calendar
from app.calendar.production import ProductionCalendar
from app.control.anketa_service import AnketaService
from app.control.roadmap_service import RoadmapService
from app.control.term_calculator import TermCalculator
from app.entity.citizen import Citizen
from app.entity.clock import Clock, SystemClock
from app.entity.rule import Rule, default_rules
from app.repository.memory import CitizenRepository, PointRepository, RuleRepository


@dataclass(slots=True)
class Container:
    clock: Clock
    calendar: Calendar
    citizens: CitizenRepository
    rules: RuleRepository
    points: PointRepository
    calculator: TermCalculator
    anketa_service: AnketaService
    roadmap_service: RoadmapService


def build_container(
    *,
    clock: Clock | None = None,
    calendar: Calendar | None = None,
    rules: list[Rule] | None = None,
    citizen: Citizen | None = None,
) -> Container:
    clock = clock or SystemClock()
    calendar = calendar or ProductionCalendar()
    citizens = CitizenRepository(citizen or Citizen(id="citizen-1"))
    rule_repository = RuleRepository(rules if rules is not None else default_rules())
    points = PointRepository()
    calculator = TermCalculator(calendar)
    anketa_service = AnketaService(citizens, points, clock)
    roadmap_service = RoadmapService(citizens, rule_repository, points, calculator, clock)
    return Container(
        clock=clock,
        calendar=calendar,
        citizens=citizens,
        rules=rule_repository,
        points=points,
        calculator=calculator,
        anketa_service=anketa_service,
        roadmap_service=roadmap_service,
    )
