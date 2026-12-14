"""Разрешение на временное проживание."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(slots=True)
class RVP:
    number: str
    issue_date: date
    registration_date: date | None = None

    def update(self, number: str, issue_date: date, registration_date: date | None) -> None:
        self.number = number
        self.issue_date = issue_date
        self.registration_date = registration_date
