"""Патент: реквизиты и договоры, заключённые по этому патенту."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from app.entity.contract import Contract


@dataclass(slots=True)
class Patent:
    series: str
    number: str
    issue_date: date
    region: str
    profession: str
    contracts: list[Contract] = field(default_factory=list)

    @property
    def earliest_contract_date(self) -> date | None:
        if not self.contracts:
            return None
        return min(contract.conclusion_date for contract in self.contracts)
