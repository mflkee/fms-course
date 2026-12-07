"""Калькулятор сроков: база срока плюс значение в месяцах или рабочих днях."""

from __future__ import annotations

from datetime import date

from app.calendar.base import Calendar
from app.entity.citizen import Citizen
from app.entity.rule import Rule


class TermCalculator:
    def __init__(self, calendar: Calendar) -> None:
        self._calendar = calendar

    def planned_date(self, rule: Rule, citizen: Citizen) -> date:
        return rule.planned_date(citizen, self._calendar)
