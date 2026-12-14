"""Договор: вид и дата заключения."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.entity.enums import ContractKind


@dataclass(slots=True)
class Contract:
    kind: ContractKind
    conclusion_date: date

    def update(self, kind: ContractKind, conclusion_date: date) -> None:
        self.kind = kind
        self.conclusion_date = conclusion_date
