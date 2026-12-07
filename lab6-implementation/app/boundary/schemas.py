"""Pydantic-схемы границы: форма запроса и ответа."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.entity.enums import ContractKind, PointStatus


class AnketaRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    series: str = Field(min_length=1, max_length=20, description="Серия патента")
    number: str = Field(min_length=1, max_length=20, description="Номер патента")
    issue_date: date = Field(description="Дата выдачи патента")
    region: str = Field(min_length=1, max_length=100, description="Регион")
    profession: str = Field(min_length=1, max_length=200, description="Профессия")

    contract_kind: ContractKind | None = Field(
        default=None, description="Вид договора: трудовой или ГПХ"
    )
    contract_date: date | None = Field(default=None, description="Дата заключения договора")

    rvp_number: str | None = Field(default=None, min_length=1, max_length=30)
    rvp_issue_date: date | None = Field(default=None, description="Дата выдачи РВП")
    rvp_registration_date: date | None = Field(default=None, description="Дата регистрации по РВП")


class AnketaResponse(BaseModel):
    citizen_id: str
    message: str
    patent_series: str
    patent_number: str
    has_contract: bool
    has_rvp: bool


class RoadmapPointResponse(BaseModel):
    rule_code: str
    rule_section: str
    title: str
    planned_date: date
    text: str
    status: PointStatus
    days_left: int
    urgent: bool


class RoadmapResponse(BaseModel):
    citizen_id: str
    points: list[RoadmapPointResponse]


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
