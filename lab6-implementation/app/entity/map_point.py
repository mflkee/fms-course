"""Пункт дорожной карты — снимок правила на момент выдачи."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.entity.enums import PointStatus


@dataclass(frozen=True, slots=True)
class MapPoint:
    rule_code: str
    title: str
    planned_date: date
    text: str
    status: PointStatus
    days_left: int
    urgent: bool
    rule_section: str = ""
