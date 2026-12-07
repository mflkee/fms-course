"""Правило дорожной карты.

Правило — это данные: код, срок, база срока, условие включения и текст. Сервис
карты не содержит ветвлений «если 7.1», «если 10.3»: он перебирает каталог
правил и для каждого вызывает одни и те же методы.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.calendar.base import Calendar
from app.entity.citizen import Citizen
from app.entity.enums import BaseDate, PointStatus, RuleKind, TermUnit
from app.entity.periods import add_months


@dataclass(frozen=True, slots=True)
class Rule:
    code: str
    section: str
    title: str
    kind: RuleKind
    term_value: int
    term_unit: TermUnit
    base: BaseDate
    condition: str

    def applies(self, citizen: Citizen) -> bool:
        if self.kind is RuleKind.EMPLOYMENT:
            return citizen.patent is not None
        if self.kind is RuleKind.NOTIFICATION:
            return citizen.patent is not None and bool(citizen.patent.contracts)
        if self.kind is RuleKind.RVP_REGISTRATION:
            return citizen.rvp is not None
        return False

    def base_date(self, citizen: Citizen) -> date:
        if self.base is BaseDate.PATENT_ISSUE:
            if citizen.patent is None:
                raise ValueError("для правила нужен патент")
            return citizen.patent.issue_date
        if citizen.rvp is None:
            raise ValueError("для правила нужно РВП")
        return citizen.rvp.issue_date

    def planned_date(self, citizen: Citizen, calendar: Calendar) -> date:
        base = self.base_date(citizen)
        if self.term_unit is TermUnit.MONTHS:
            return add_months(base, self.term_value)
        if self.term_unit is TermUnit.WORKING_DAYS:
            return calendar.add_working_days(base, self.term_value)
        raise ValueError(f"неизвестная единица срока: {self.term_unit}")

    def completion_date(self, citizen: Citizen) -> date | None:
        if self.kind is RuleKind.EMPLOYMENT:
            if citizen.patent is None:
                return None
            return citizen.patent.earliest_contract_date
        if self.kind is RuleKind.RVP_REGISTRATION:
            if citizen.rvp is None:
                return None
            return citizen.rvp.registration_date
        # Уведомление МВД система не подтверждает: даты отправки в анкете нет.
        return None

    def status(self, citizen: Citizen, planned_date: date, today: date) -> PointStatus:
        if self.kind is RuleKind.NOTIFICATION:
            return PointStatus.EXPIRED if today > planned_date else PointStatus.IN_PROGRESS
        completed = self.completion_date(citizen)
        if completed is not None:
            if completed <= planned_date:
                return PointStatus.DONE
            return PointStatus.DONE_LATE
        return PointStatus.EXPIRED if today > planned_date else PointStatus.IN_PROGRESS

    def text(self, citizen: Citizen, planned_date: date, status: PointStatus) -> str:
        if self.kind is RuleKind.EMPLOYMENT:
            return self._employment_text(citizen, planned_date, status)
        if self.kind is RuleKind.NOTIFICATION:
            return self._notification_text(citizen, planned_date, status)
        return self._rvp_text(citizen, planned_date, status)

    def _employment_text(self, citizen: Citizen, planned_date: date, status: PointStatus) -> str:
        contract_date = self.completion_date(citizen)
        if status is PointStatus.DONE:
            return f"Трудоустройство выполнено: договор от {contract_date:%d.%m.%Y}."
        if status is PointStatus.DONE_LATE:
            return (
                "Договор заключён позже срока: он должен был быть заключён не позднее "
                f"{planned_date:%d.%m.%Y}. Договор от {contract_date:%d.%m.%Y}."
            )
        if status is PointStatus.EXPIRED:
            return (
                "Срок истёк: с даты выдачи патента прошло больше двух месяцев. "
                "Проверьте, трудоустроены ли вы."
            )
        return (
            "Вам необходимо трудоустроиться. Срок: "
            f"до {planned_date:%d.%m.%Y} (2 месяца с даты выдачи патента)."
        )

    def _notification_text(self, citizen: Citizen, planned_date: date, status: PointStatus) -> str:
        contracts = []
        if citizen.patent is not None:
            contracts = [
                f"{contract.kind.value} от {contract.conclusion_date:%d.%m.%Y}"
                for contract in citizen.patent.contracts
            ]
        template = "Шаблон письма: ФИО — ______, работодатель — ______, адресат — ______."
        if status is PointStatus.EXPIRED:
            return (
                "Срок уведомления истёк: с даты выдачи патента прошло больше двух "
                "месяцев. Проверьте, направлено ли уведомление. " + template
            )
        contracts_text = f" Договоры: {', '.join(contracts)}." if contracts else ""
        return (
            "Направить в МВД уведомление с копией договора через Госуслуги или по "
            f"почте. Срок: до {planned_date:%d.%m.%Y}.{contracts_text} "
            "Система не подтверждает отправку: пункт остаётся напоминанием. " + template
        )

    def _rvp_text(self, citizen: Citizen, planned_date: date, status: PointStatus) -> str:
        registration_date = self.completion_date(citizen)
        if status is PointStatus.DONE:
            return f"Регистрация выполнена: {registration_date:%d.%m.%Y}."
        if status is PointStatus.DONE_LATE:
            return (
                "Регистрация выполнена позже срока: она должна была быть не позднее "
                f"{planned_date:%d.%m.%Y}. Дата регистрации: "
                f"{registration_date:%d.%m.%Y}."
            )
        if status is PointStatus.EXPIRED:
            return (
                "Срок регистрации истёк: с даты получения РВП прошло больше 7 рабочих "
                "дней. Проверьте, подана ли регистрация."
            )
        return (
            "Зарегистрироваться по месту проживания. Срок: 7 рабочих дней с даты "
            f"получения РВП, до {planned_date:%d.%m.%Y}."
        )


def default_rules() -> list[Rule]:
    return [
        Rule(
            code="7.1",
            section="7",
            title="Трудоустройство",
            kind=RuleKind.EMPLOYMENT,
            term_value=2,
            term_unit=TermUnit.MONTHS,
            base=BaseDate.PATENT_ISSUE,
            condition="патент получен",
        ),
        Rule(
            code="7.2",
            section="7",
            title="Уведомление МВД",
            kind=RuleKind.NOTIFICATION,
            term_value=2,
            term_unit=TermUnit.MONTHS,
            base=BaseDate.PATENT_ISSUE,
            condition="договор заключён",
        ),
        Rule(
            code="10.3",
            section="10",
            title="Регистрация по РВП",
            kind=RuleKind.RVP_REGISTRATION,
            term_value=7,
            term_unit=TermUnit.WORKING_DAYS,
            base=BaseDate.RVP_ISSUE,
            condition="РВП получено",
        ),
    ]
