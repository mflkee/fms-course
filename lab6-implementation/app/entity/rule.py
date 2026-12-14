"""Правило дорожной карты — запись каталога.

Всё, чем пункты отличаются друг от друга, задано данными: условие включения,
срок (значение, единица, база), какая дата означает выполнение и тексты для
каждого статуса. Поэтому новый пункт карты, который опирается на уже
известные данные анкеты, добавляется записью каталога без изменения кода.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date
from types import MappingProxyType

from app.entity.citizen import Citizen
from app.entity.enums import BaseDate, Condition, DoneFact, PointStatus, TermUnit

# Как база срока звучит в тексте пункта: «2 месяца с даты выдачи патента».
BASE_PHRASES: Mapping[BaseDate, str] = MappingProxyType(
    {
        BaseDate.PATENT_ISSUE: "с даты выдачи патента",
        BaseDate.RVP_ISSUE: "с даты получения РВП",
    }
)

# Формы слова для чисел: 1 месяц, 2 месяца, 5 месяцев.
_UNIT_FORMS: Mapping[TermUnit, tuple[str, str, str]] = MappingProxyType(
    {
        TermUnit.MONTHS: ("месяц", "месяца", "месяцев"),
        TermUnit.WORKING_DAYS: ("рабочий день", "рабочих дня", "рабочих дней"),
    }
)

# Какие тексты обязательны: если выполнение подтверждается датой анкеты, пункт
# может получить любой из четырёх статусов, иначе только «в работе» и «срок истёк».
_ALWAYS = frozenset({PointStatus.IN_PROGRESS, PointStatus.EXPIRED})
_ALL = frozenset(PointStatus)
_PLACEHOLDERS = {"plan": "", "done": "", "contracts": "", "term": "", "base": ""}


def term_text(value: int, unit: TermUnit) -> str:
    """«2 месяца», «7 рабочих дней», «21 рабочий день»."""
    one, few, many = _UNIT_FORMS[unit]
    if value % 10 == 1 and value % 100 != 11:
        form = one
    elif value % 10 in (2, 3, 4) and value % 100 not in (12, 13, 14):
        form = few
    else:
        form = many
    return f"{value} {form}"


@dataclass(frozen=True, slots=True)
class Rule:
    """``code`` — технический ключ реализации (как id): в модели проектирования
    его нет, номер пункта дорожной карты не часть предметной области."""

    code: str
    title: str
    condition: Condition
    term_value: int
    term_unit: TermUnit
    base: BaseDate
    done_fact: DoneFact
    # шаблоны не участвуют в хеше: словарь не хешируется, а правило должно хешироваться
    texts: Mapping[PointStatus, str] = field(hash=False)

    def __post_init__(self) -> None:
        """Неполная или ошибочная запись каталога видна при запуске, а не у пользователя."""
        required = _ALWAYS if self.done_fact is DoneFact.NONE else _ALL
        missing = required - set(self.texts)
        if missing:
            names = ", ".join(sorted(status.value for status in missing))
            raise ValueError(f"правило «{self.title}»: нет текстов для статусов: {names}")
        for status, template in self.texts.items():
            try:
                template.format(**_PLACEHOLDERS)
            except (KeyError, IndexError, ValueError) as error:
                raise ValueError(
                    f"правило «{self.title}»: ошибка в шаблоне для статуса «{status.value}»: {error}"
                ) from error
        # frozen-класс: шаблоны тоже нельзя поменять после создания правила
        object.__setattr__(self, "texts", MappingProxyType(dict(self.texts)))

    def applies(self, citizen: Citizen) -> bool:
        return citizen.matches(self.condition)

    @staticmethod
    def status(done: date | None, planned_date: date, today: date) -> PointStatus:
        if done is not None:
            return PointStatus.DONE if done <= planned_date else PointStatus.DONE_LATE
        return PointStatus.EXPIRED if today > planned_date else PointStatus.IN_PROGRESS

    def text(
        self, citizen: Citizen, planned_date: date, status: PointStatus, done: date | None
    ) -> str:
        """Подставить в шаблон текста плановую дату, дату выполнения и договоры."""
        return self.texts[status].format(
            plan=f"{planned_date:%d.%m.%Y}",
            done=f"{done:%d.%m.%Y}" if done else "",
            contracts=citizen.contracts_text(),
            term=term_text(self.term_value, self.term_unit),
            base=BASE_PHRASES[self.base],
        )


_LETTER = "Шаблон письма: ФИО — ______, работодатель — ______, адресат — ______."


def default_rules() -> list[Rule]:
    return [
        Rule(
            code="7.1",
            title="Трудоустройство",
            condition=Condition.PATENT,
            term_value=2,
            term_unit=TermUnit.MONTHS,
            base=BaseDate.PATENT_ISSUE,
            done_fact=DoneFact.CONTRACT_DATE,
            texts={
                PointStatus.IN_PROGRESS: (
                    "Вам необходимо трудоустроиться. Срок: до {plan} ({term} {base})."
                ),
                PointStatus.DONE: "Трудоустройство выполнено: договор от {done}.",
                PointStatus.DONE_LATE: (
                    "Договор заключён позже срока: он должен был быть заключён "
                    "не позднее {plan}. Договор от {done}."
                ),
                PointStatus.EXPIRED: (
                    "Срок истёк {plan} ({term} {base}). Проверьте, трудоустроены ли вы."
                ),
            },
        ),
        Rule(
            code="7.2",
            title="Уведомление МВД",
            condition=Condition.CONTRACT,
            term_value=2,
            term_unit=TermUnit.MONTHS,
            base=BaseDate.PATENT_ISSUE,
            # Даты отправки в анкете нет: система не может подтвердить уведомление,
            # поэтому статусов «выполнено» у этого пункта не бывает.
            done_fact=DoneFact.NONE,
            texts={
                PointStatus.IN_PROGRESS: (
                    "Направить в МВД уведомление с копией договора через Госуслуги "
                    "или по почте. Срок: до {plan} ({term} {base}). Договоры: {contracts}. "
                    "Система не подтверждает отправку: пункт остаётся напоминанием. " + _LETTER
                ),
                PointStatus.EXPIRED: (
                    "Срок уведомления истёк {plan} ({term} {base}). "
                    "Проверьте, направлено ли уведомление. " + _LETTER
                ),
            },
        ),
        Rule(
            code="10.3",
            title="Регистрация по РВП",
            condition=Condition.RVP,
            term_value=7,
            term_unit=TermUnit.WORKING_DAYS,
            base=BaseDate.RVP_ISSUE,
            done_fact=DoneFact.RVP_REGISTRATION_DATE,
            texts={
                PointStatus.IN_PROGRESS: (
                    "Зарегистрироваться по месту проживания. Срок: до {plan} ({term} {base})."
                ),
                PointStatus.DONE: "Регистрация выполнена: {done}.",
                PointStatus.DONE_LATE: (
                    "Регистрация выполнена позже срока: она должна была быть "
                    "не позднее {plan}. Дата регистрации: {done}."
                ),
                PointStatus.EXPIRED: (
                    "Срок регистрации истёк {plan} ({term} {base}). "
                    "Проверьте, подана ли регистрация."
                ),
            },
        ),
    ]
