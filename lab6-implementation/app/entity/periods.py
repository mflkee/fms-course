"""Арифметика сроков.

Календарные месяцы считаются с прижатием дня к концу месяца: 31 января +
1 месяц = 28 февраля (или 29 февраля в високосный год). Рабочие дни считает
отдельный календарь, потому что ему нужны праздники.
"""

from __future__ import annotations

import calendar
from datetime import date


def add_months(start: date, months: int) -> date:
    if months < 0:
        raise ValueError("количество месяцев не может быть отрицательным")
    month_index = start.month - 1 + months
    year = start.year + month_index // 12
    month = month_index % 12 + 1
    day = min(start.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)
