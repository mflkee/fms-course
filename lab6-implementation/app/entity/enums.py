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


class Condition(StrEnum):
    """Условие включения пункта в карту: какие данные анкеты должны быть."""

    PATENT = "патент получен"
    CONTRACT = "договор заключён"
    RVP = "РВП получено"


class DoneFact(StrEnum):
    """Какая дата анкеты означает, что пункт выполнен."""

    CONTRACT_DATE = "дата заключения договора"
    RVP_REGISTRATION_DATE = "дата регистрации по РВП"
    NONE = "не подтверждается"
