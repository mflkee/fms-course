"""Интерфейс календаря: рабочие дни и праздники."""

from __future__ import annotations

from datetime import date
from typing import Protocol


class Calendar(Protocol):
    def add_working_days(self, start: date, days: int) -> date: ...
