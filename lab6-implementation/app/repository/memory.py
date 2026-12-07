"""In-memory репозитории.

Репозиторий анкет отдаёт и принимает копии агрегата. Сервис правит копию и
сохраняет её целиком, поэтому частично изменённая анкета не становится видна
другим запросам.
"""

from __future__ import annotations

from copy import deepcopy
from threading import RLock

from app.entity.citizen import Citizen
from app.entity.map_point import MapPoint
from app.entity.rule import Rule


class CitizenRepository:
    def __init__(self, citizen: Citizen) -> None:
        self._citizen = deepcopy(citizen)
        self._lock = RLock()

    def find(self) -> Citizen:
        with self._lock:
            return deepcopy(self._citizen)

    def save(self, citizen: Citizen) -> None:
        with self._lock:
            self._citizen = deepcopy(citizen)


class RuleRepository:
    def __init__(self, rules: list[Rule]) -> None:
        self._rules = list(rules)

    def rules_for(self, citizen: Citizen) -> list[Rule]:
        return [rule for rule in self._rules if rule.applies(citizen)]


class PointRepository:
    def __init__(self) -> None:
        self._points: dict[str, list[MapPoint]] = {}
        self._lock = RLock()

    def save(self, citizen_id: str, points: list[MapPoint]) -> None:
        with self._lock:
            self._points[citizen_id] = list(points)

    def for_citizen(self, citizen_id: str) -> list[MapPoint]:
        with self._lock:
            return list(self._points.get(citizen_id, []))

    def delete(self, citizen_id: str) -> None:
        with self._lock:
            self._points.pop(citizen_id, None)
