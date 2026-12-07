"""Иностранный гражданин — агрегат анкеты и дорожной карты."""

from __future__ import annotations

from dataclasses import dataclass, field

from app.entity.map_point import MapPoint
from app.entity.patent import Patent
from app.entity.rvp import RVP


@dataclass(slots=True)
class Citizen:
    id: str
    patent: Patent | None = None
    rvp: RVP | None = None
    points: list[MapPoint] = field(default_factory=list)

    def update_anketa(self, patent: Patent, rvp: RVP | None) -> None:
        """Заменить анкету целиком.

        Повторное сохранение обновляет данные, а не добавляет второй патент:
        в сценарии у гражданина одна анкета, а история патентов не ведётся.
        """
        self.patent = patent
        self.rvp = rvp
        # Пункты — производные от анкеты: после её изменения старые снимки
        # недействительны, карта будет построена заново.
        self.points.clear()
