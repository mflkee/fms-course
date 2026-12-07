"""Служебные эндпоинты."""

from __future__ import annotations

from fastapi import APIRouter

from app.boundary.schemas import HealthResponse

router = APIRouter(tags=["служебное"])


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="fms-lab6", version="3.0.0")
