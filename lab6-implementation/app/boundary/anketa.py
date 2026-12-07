"""Экран анкеты: операция сохранитьАнкету."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.boundary.deps import get_container
from app.boundary.schemas import AnketaRequest, AnketaResponse
from app.container import Container
from app.control.anketa_service import AnketaData

router = APIRouter(prefix="/api/v1", tags=["анкета"])


@router.put("/anketa", response_model=AnketaResponse)
def save_anketa(
    payload: AnketaRequest,
    container: Container = Depends(get_container),
) -> AnketaResponse:
    citizen = container.anketa_service.save(AnketaData(**payload.model_dump()))
    patent = citizen.patent
    assert patent is not None  # сервис сохраняет анкету только с патентом
    return AnketaResponse(
        citizen_id=citizen.id,
        message="Анкета сохранена",
        patent_series=patent.series,
        patent_number=patent.number,
        has_contract=bool(patent.contracts),
        has_rvp=citizen.rvp is not None,
    )
