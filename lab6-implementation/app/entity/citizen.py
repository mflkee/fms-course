"""Иностранный гражданин — агрегат анкеты и дорожной карты."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from app.entity.anketa import AnketaData
from app.entity.enums import BaseDate, Condition, DoneFact
from app.entity.map_point import MapPoint
from app.entity.patent import Patent
from app.entity.rvp import RVP


@dataclass(slots=True)
class Citizen:
    id: str
    patent: Patent | None = None
    rvp: RVP | None = None
    # Карта производная: СервисКарты строит её при каждом запросе и связывает
    # пункты с гражданином, но в хранилище она не попадает (лаб. 1, П2:
    # «прогресс не хранит», статусы пересчитываются при каждом показе).
    points: list[MapPoint] = field(default_factory=list)

    def update_anketa(self, data: AnketaData) -> None:
        """Внести анкету. Агрегат сам создаёт свои части или обновляет их.

        Гражданин хранит действующий патент (0..1): повторное сохранение
        обновляет его реквизиты, договор и РВП (лаб. 3, альтернативы 1.3 и 1.4).
        """
        series, number = data.series.strip(), data.number.strip()
        region, profession = data.region.strip(), data.profession.strip()
        if self.patent is None:
            self.patent = Patent(series, number, data.issue_date, region, profession)
        else:
            self.patent.update(series, number, data.issue_date, region, profession)
        self.patent.set_contract(data.contract_kind, data.contract_date)

        if not data.has_rvp:
            self.rvp = None
            return
        assert data.rvp_number is not None and data.rvp_issue_date is not None
        rvp_number = data.rvp_number.strip()
        if self.rvp is None:
            self.rvp = RVP(rvp_number, data.rvp_issue_date, data.rvp_registration_date)
        else:
            self.rvp.update(rvp_number, data.rvp_issue_date, data.rvp_registration_date)

    def set_map(self, points: list[MapPoint]) -> None:
        """Связать пункты карты с гражданином (лаб. 3: «каждый пункт связан с гражданином»)."""
        self.points = list(points)

    def matches(self, condition: Condition) -> bool:
        """Выполнено ли условие включения пункта."""
        if condition is Condition.PATENT:
            return self.patent is not None
        if condition is Condition.CONTRACT:
            return self.patent is not None and bool(self.patent.contracts)
        if condition is Condition.RVP:
            return self.rvp is not None
        raise ValueError(f"неизвестное условие: {condition}")

    def base_date(self, base: BaseDate) -> date:
        """База срока: дата, от которой считается плановая дата пункта."""
        if base is BaseDate.PATENT_ISSUE:
            if self.patent is None:
                raise ValueError("для этой базы срока нужен патент")
            return self.patent.issue_date
        if base is BaseDate.RVP_ISSUE:
            if self.rvp is None:
                raise ValueError("для этой базы срока нужно РВП")
            return self.rvp.issue_date
        raise ValueError(f"неизвестная база срока: {base}")

    def done_date(self, fact: DoneFact) -> date | None:
        """Дата выполнения пункта или None, если пункт не выполнен."""
        if fact is DoneFact.CONTRACT_DATE:
            return self.patent.earliest_contract_date if self.patent else None
        if fact is DoneFact.RVP_REGISTRATION_DATE:
            return self.rvp.registration_date if self.rvp else None
        return None

    def contracts_text(self) -> str:
        if self.patent is None:
            return ""
        return ", ".join(
            f"{contract.kind.value} от {contract.conclusion_date:%d.%m.%Y}"
            for contract in self.patent.contracts
        )
