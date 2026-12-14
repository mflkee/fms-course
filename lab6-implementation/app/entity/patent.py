"""Патент: реквизиты и договоры, заключённые по этому патенту."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from app.entity.contract import Contract
from app.entity.enums import ContractKind


@dataclass(slots=True)
class Patent:
    series: str
    number: str
    issue_date: date
    region: str
    profession: str
    contracts: list[Contract] = field(default_factory=list)

    def update(
        self, series: str, number: str, issue_date: date, region: str, profession: str
    ) -> None:
        self.series = series
        self.number = number
        self.issue_date = issue_date
        self.region = region
        self.profession = profession

    def set_contract(self, kind: ContractKind | None, conclusion_date: date | None) -> None:
        """Договор из анкеты: создать, обновить или убрать.

        Анкета передаёт один договор. Если договор уже есть, его атрибуты
        обновляются (лаб. 3, альтернатива 1.3), а не создаётся второй экземпляр.
        """
        if kind is None or conclusion_date is None:
            self.contracts.clear()
        elif self.contracts:
            self.contracts[0].update(kind, conclusion_date)
        else:
            self.contracts.append(Contract(kind=kind, conclusion_date=conclusion_date))

    @property
    def earliest_contract_date(self) -> date | None:
        if not self.contracts:
            return None
        return min(contract.conclusion_date for contract in self.contracts)
