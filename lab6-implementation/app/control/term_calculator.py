"""Калькулятор сроков: база срока плюс значение в месяцах или рабочих днях."""

from __future__ import annotations

from datetime import date

from app.calendar.base import Calendar
from app.entity.citizen import Citizen
from app.entity.enums import TermUnit
from app.entity.periods import add_months
from app.entity.rule import Rule


class TermCalculator:
    def __init__(self, calendar: Calendar) -> None:
        self._calendar = calendar

    def planned_date(self, rule: Rule, citizen: Citizen) -> date:
        base = citizen.base_date(rule.base)
        if rule.term_unit is TermUnit.MONTHS:
            return self._add_months(base, rule.term_value)
        if rule.term_unit is TermUnit.WORKING_DAYS:
            return self._calendar.add_working_days(base, rule.term_value)
        raise ValueError(f"неизвестная единица срока: {rule.term_unit}")

    @staticmethod
    def _add_months(base: date, months: int) -> date:
        """прибавитьМесяцы: день месяца прижимается к концу короткого месяца."""
        return add_months(base, months)
