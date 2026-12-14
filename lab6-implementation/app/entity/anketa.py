"""Данные анкеты — структура, которую экран передаёт сервису, а сервис агрегату."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.entity.enums import ContractKind


@dataclass(frozen=True, slots=True)
class AnketaData:
    series: str
    number: str
    issue_date: date
    region: str
    profession: str
    contract_kind: ContractKind | None = None
    contract_date: date | None = None
    rvp_number: str | None = None
    rvp_issue_date: date | None = None
    rvp_registration_date: date | None = None

    @property
    def has_contract(self) -> bool:
        return self.contract_kind is not None and self.contract_date is not None

    @property
    def has_rvp(self) -> bool:
        return bool(self.rvp_number and self.rvp_number.strip()) and self.rvp_issue_date is not None
