"""Запись каталога правил: проверка полноты и тексты из данных правила."""

from datetime import date

import pytest

from app.entity.anketa import AnketaData
from app.entity.citizen import Citizen
from app.entity.enums import BaseDate, Condition, DoneFact, PointStatus, TermUnit
from app.entity.rule import Rule, term_text

ALL_TEXTS = {
    PointStatus.IN_PROGRESS: "До {plan} ({term} {base}).",
    PointStatus.DONE: "Сделано {done}.",
    PointStatus.DONE_LATE: "Сделано {done}, позже {plan}.",
    PointStatus.EXPIRED: "Срок истёк {plan}.",
}


def make_rule(**changes):
    fields = {
        "code": "X",
        "title": "Проверочный пункт",
        "condition": Condition.PATENT,
        "term_value": 2,
        "term_unit": TermUnit.MONTHS,
        "base": BaseDate.PATENT_ISSUE,
        "done_fact": DoneFact.CONTRACT_DATE,
        "texts": ALL_TEXTS,
    }
    fields.update(changes)
    return Rule(**fields)


def test_rule_with_done_fact_needs_all_four_texts():
    texts = {k: v for k, v in ALL_TEXTS.items() if k is not PointStatus.DONE_LATE}
    with pytest.raises(ValueError, match="выполнено с просрочкой"):
        make_rule(texts=texts)


def test_rule_without_done_fact_needs_in_progress_and_expired():
    with pytest.raises(ValueError, match="срок истёк"):
        make_rule(done_fact=DoneFact.NONE, texts={PointStatus.IN_PROGRESS: "До {plan}."})
    rule = make_rule(
        done_fact=DoneFact.NONE,
        texts={PointStatus.IN_PROGRESS: "До {plan}.", PointStatus.EXPIRED: "Истёк {plan}."},
    )
    assert rule.title == "Проверочный пункт"


def test_unknown_placeholder_is_rejected():
    with pytest.raises(ValueError, match="ошибка в шаблоне"):
        make_rule(texts={**ALL_TEXTS, PointStatus.DONE: "Сделано {когда}."})


def test_texts_cannot_be_changed_after_creation():
    rule = make_rule()
    with pytest.raises(TypeError):
        rule.texts[PointStatus.DONE] = "другой текст"


def test_rule_is_hashable():
    """Правило неизменяемое, поэтому его можно положить в множество."""
    first, second = make_rule(), make_rule(code="Y")
    assert len({first, second, first}) == 2


def test_term_in_text_comes_from_rule_data():
    citizen = Citizen(id="c")
    citizen.update_anketa(
        AnketaData(
            series="72 26",
            number="000001",
            issue_date=date(2026, 11, 1),
            region="72",
            profession="Водитель автомобиля",
        )
    )
    rule = make_rule(term_value=3)
    text = rule.text(citizen, date(2027, 2, 1), PointStatus.IN_PROGRESS, None)
    assert text == "До 01.02.2027 (3 месяца с даты выдачи патента)."


@pytest.mark.parametrize(
    ("value", "unit", "expected"),
    [
        (1, TermUnit.MONTHS, "1 месяц"),
        (2, TermUnit.MONTHS, "2 месяца"),
        (5, TermUnit.MONTHS, "5 месяцев"),
        (11, TermUnit.MONTHS, "11 месяцев"),
        (7, TermUnit.WORKING_DAYS, "7 рабочих дней"),
        (21, TermUnit.WORKING_DAYS, "21 рабочий день"),
        (22, TermUnit.WORKING_DAYS, "22 рабочих дня"),
    ],
)
def test_term_text_forms(value, unit, expected):
    assert term_text(value, unit) == expected
