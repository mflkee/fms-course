"""Календарь и арифметика сроков."""

from __future__ import annotations

from datetime import date

import pytest

from app.calendar.production import ProductionCalendar
from app.entity.periods import add_months


def test_add_months_clamps_day():
    assert add_months(date(2026, 1, 31), 1) == date(2026, 2, 28)
    assert add_months(date(2028, 1, 31), 1) == date(2028, 2, 29)


def test_add_months_crosses_year():
    assert add_months(date(2026, 12, 15), 2) == date(2027, 2, 15)


def test_add_working_days_skips_weekend():
    calendar = ProductionCalendar(holidays=frozenset())
    # Пятница + 1 рабочий день = понедельник.
    assert calendar.add_working_days(date(2026, 12, 4), 1) == date(2026, 12, 7)


def test_add_working_days_skips_holiday():
    calendar = ProductionCalendar(holidays=frozenset({date(2026, 12, 8)}))
    assert calendar.add_working_days(date(2026, 12, 7), 1) == date(2026, 12, 9)


def test_add_zero_working_days_returns_start():
    calendar = ProductionCalendar(holidays=frozenset())
    assert calendar.add_working_days(date(2026, 12, 7), 0) == date(2026, 12, 7)


def test_negative_working_days_is_rejected():
    calendar = ProductionCalendar(holidays=frozenset())
    with pytest.raises(ValueError):
        calendar.add_working_days(date(2026, 12, 7), -1)


def test_is_working_day():
    calendar = ProductionCalendar(holidays=frozenset({date(2026, 12, 8)}))
    assert calendar.is_working_day(date(2026, 12, 7)) is True
    assert calendar.is_working_day(date(2026, 12, 8)) is False
    assert calendar.is_working_day(date(2026, 12, 12)) is False
