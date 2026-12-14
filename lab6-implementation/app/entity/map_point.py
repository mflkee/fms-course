"""Пункт дорожной карты: результат применения правила к анкете."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.entity.enums import PointStatus

URGENT_DAYS = 7


@dataclass(frozen=True, slots=True)
class MapPoint:
    rule_code: str
    title: str
    planned_date: date
    text: str
    status: PointStatus
    days_left: int
    urgent: bool

    @classmethod
    def create(
        cls,
        *,
        rule_code: str,
        title: str,
        planned_date: date,
        text: str,
        status: PointStatus,
        today: date,
    ) -> MapPoint:
        """Остаток дней и признак срочности производные: считаются здесь."""
        days_left = (planned_date - today).days
        open_point = status in (PointStatus.IN_PROGRESS, PointStatus.EXPIRED)
        return cls(
            rule_code=rule_code,
            title=title,
            planned_date=planned_date,
            text=text,
            status=status,
            days_left=days_left,
            urgent=open_point and days_left <= URGENT_DAYS,
        )
