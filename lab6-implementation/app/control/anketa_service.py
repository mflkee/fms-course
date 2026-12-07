"""Сервис анкеты: проверка данных и сохранение агрегата."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.entity.citizen import Citizen
from app.entity.clock import Clock
from app.entity.contract import Contract
from app.entity.enums import ContractKind
from app.entity.patent import Patent
from app.entity.rvp import RVP
from app.errors import DomainError
from app.repository.memory import CitizenRepository, PointRepository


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


class AnketaService:
    def __init__(
        self,
        citizens: CitizenRepository,
        points: PointRepository,
        clock: Clock,
    ) -> None:
        self._citizens = citizens
        self._points = points
        self._clock = clock

    def save(self, data: AnketaData) -> Citizen:
        self._validate(data)
        citizen = self._citizens.find()

        patent = Patent(
            series=data.series.strip(),
            number=data.number.strip(),
            issue_date=data.issue_date,
            region=data.region.strip(),
            profession=data.profession.strip(),
        )
        if data.contract_kind is not None and data.contract_date is not None:
            patent.contracts.append(
                Contract(kind=data.contract_kind, conclusion_date=data.contract_date)
            )

        rvp = None
        if data.rvp_number is not None and data.rvp_issue_date is not None:
            rvp = RVP(
                number=data.rvp_number.strip(),
                issue_date=data.rvp_issue_date,
                registration_date=data.rvp_registration_date,
            )

        citizen.update_anketa(patent, rvp)
        self._citizens.save(citizen)
        self._points.delete(citizen.id)
        return citizen

    def _validate(self, data: AnketaData) -> None:
        self._require(data.series, "series", "серия патента")
        self._require(data.number, "number", "номер патента")
        self._require(data.region, "region", "регион")
        self._require(data.profession, "profession", "профессия")
        self._not_future(data.issue_date, "issue_date", "дата выдачи патента")

        has_kind = data.contract_kind is not None
        has_date = data.contract_date is not None
        if has_kind != has_date:
            raise DomainError(
                "Вид договора и дата заключения заполняются вместе",
                code="CONTRACT_PAIR_REQUIRED",
                field="contract_kind" if has_kind else "contract_date",
            )
        if data.contract_date is not None:
            self._not_future(data.contract_date, "contract_date", "дата заключения договора")
            if data.contract_date < data.issue_date:
                raise DomainError(
                    "Дата договора не может быть раньше даты выдачи патента",
                    code="CONTRACT_BEFORE_PATENT",
                    field="contract_date",
                )

        has_rvp_number = data.rvp_number is not None and bool(data.rvp_number.strip())
        has_rvp_issue = data.rvp_issue_date is not None
        if has_rvp_number != has_rvp_issue:
            raise DomainError(
                "Номер РВП и дата выдачи заполняются вместе",
                code="RVP_PAIR_REQUIRED",
                field="rvp_number" if has_rvp_number else "rvp_issue_date",
            )
        if data.rvp_issue_date is not None:
            self._not_future(data.rvp_issue_date, "rvp_issue_date", "дата выдачи РВП")
        if data.rvp_registration_date is not None:
            if data.rvp_issue_date is None:
                raise DomainError(
                    "Дата регистрации невозможна без РВП",
                    code="RVP_REQUIRED",
                    field="rvp_registration_date",
                )
            self._not_future(
                data.rvp_registration_date,
                "rvp_registration_date",
                "дата регистрации по РВП",
            )
            if data.rvp_registration_date < data.rvp_issue_date:
                raise DomainError(
                    "Дата регистрации не может быть раньше даты выдачи РВП",
                    code="RVP_REGISTRATION_BEFORE_ISSUE",
                    field="rvp_registration_date",
                )

    @staticmethod
    def _require(value: str, field: str, label: str) -> None:
        if not value or not value.strip():
            raise DomainError(
                f"Заполните поле: {label}",
                code="FIELD_REQUIRED",
                field=field,
            )

    def _not_future(self, value: date, field: str, label: str) -> None:
        if value > self._clock.today():
            raise DomainError(
                f"{label.capitalize()} не может быть позже сегодняшней",
                code="DATE_IN_FUTURE",
                field=field,
            )
