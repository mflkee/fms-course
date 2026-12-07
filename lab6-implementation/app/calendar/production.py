"""Производственный календарь.

В учебной реализации хранится фиксированный набор праздников. Отдельный
интерфейс Calendar позволяет подставить в тестах календарь с известными
нерабочими днями, не меняя сервисы.
"""

from __future__ import annotations

from datetime import date, timedelta

# Основные нерабочие праздничные дни РФ на период, который встречается в
# демонстрационных данных. Переносы выходных здесь не моделируются: для
# лабораторной важно, что календарь умеет пропускать выходные и праздники.
DEFAULT_HOLIDAYS: frozenset[date] = frozenset(
    {
        date(2026, 1, 1),
        date(2026, 1, 2),
        date(2026, 1, 3),
        date(2026, 1, 4),
        date(2026, 1, 5),
        date(2026, 1, 6),
        date(2026, 1, 7),
        date(2026, 1, 8),
        date(2026, 2, 23),
        date(2026, 3, 9),
        date(2026, 5, 1),
        date(2026, 5, 11),
        date(2026, 6, 12),
        date(2026, 11, 4),
        date(2027, 1, 1),
        date(2027, 1, 2),
        date(2027, 1, 3),
        date(2027, 1, 4),
        date(2027, 1, 5),
        date(2027, 1, 6),
        date(2027, 1, 7),
        date(2027, 1, 8),
        date(2027, 2, 23),
        date(2027, 3, 8),
        date(2027, 5, 3),
        date(2027, 5, 10),
        date(2027, 6, 14),
        date(2027, 11, 4),
    }
)


class ProductionCalendar:
    def __init__(self, holidays: frozenset[date] | None = None) -> None:
        self._holidays = holidays if holidays is not None else DEFAULT_HOLIDAYS

    def is_working_day(self, value: date) -> bool:
        return value.weekday() < 5 and value not in self._holidays

    def add_working_days(self, start: date, days: int) -> date:
        if days < 0:
            raise ValueError("количество рабочих дней не может быть отрицательным")
        current = start
        remaining = days
        while remaining:
            current += timedelta(days=1)
            if self.is_working_day(current):
                remaining -= 1
        return current
