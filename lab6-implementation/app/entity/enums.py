"""Перечисления предметной области.

Значения строковые: они попадают в JSON без отдельного преобразования, а в
документации и тестах читаются так же, как в лабораторных 1–5.
"""

from __future__ import annotations

from enum import StrEnum


class ContractKind(StrEnum):
    EMPLOYMENT = "трудовой"
    CIVIL = "ГПХ"


class PointStatus(StrEnum):
    IN_PROGRESS = "в работе"
    DONE = "выполнено"
    DONE_LATE = "выполнено с просрочкой"
    EXPIRED = "срок истёк"


class TermUnit(StrEnum):
    MONTHS = "months"
    WORKING_DAYS = "working_days"


class BaseDate(StrEnum):
    PATENT_ISSUE = "patent_issue_date"
    RVP_ISSUE = "rvp_issue_date"


class RuleKind(StrEnum):
    EMPLOYMENT = "7.1"
    NOTIFICATION = "7.2"
    RVP_REGISTRATION = "10.3"
