"""Договор: вид и дата заключения."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.entity.enums import ContractKind


@dataclass(frozen=True, slots=True)
class Contract:
    kind: ContractKind
    conclusion_date: date
