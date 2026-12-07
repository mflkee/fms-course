"""Экран карты: операция запроситьДорожнуюКарту."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.boundary.deps import get_container
from app.boundary.schemas import RoadmapPointResponse, RoadmapResponse
from app.container import Container

router = APIRouter(prefix="/api/v1", tags=["дорожная карта"])


@router.get("/roadmap", response_model=RoadmapResponse)
def get_roadmap(container: Container = Depends(get_container)) -> RoadmapResponse:
    points = container.roadmap_service.build()
    return RoadmapResponse(
        citizen_id=container.citizens.find().id,
        points=[
            RoadmapPointResponse(
                rule_code=point.rule_code,
                rule_section=point.rule_section,
                title=point.title,
                planned_date=point.planned_date,
                text=point.text,
                status=point.status,
                days_left=point.days_left,
                urgent=point.urgent,
            )
            for point in points
        ],
    )
