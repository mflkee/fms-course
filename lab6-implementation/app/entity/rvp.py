"""Разрешение на временное проживание."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class RVP:
    number: str
    issue_date: date
    registration_date: date | None = None
