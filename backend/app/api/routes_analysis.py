"""Engagement pattern analytics, SQL views bundle, and CSV/Power BI export routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from app.config import get_settings, resolve_project_path
from app.services.analytics import get_engagement_patterns, get_sql_analytics_bundle
from app.services.pipeline import pipeline_state

router = APIRouter(prefix="/api", tags=["Analytics & Exports"])


@router.get("/engagement-patterns")
def get_patterns(
    platform: str | None = Query(default=None),
    content_type: str | None = Query(default=None),
    include_viral_outliers: bool = Query(default=True),
) -> dict:
    pipeline_state.ensure_initialized()
    return get_engagement_patterns(
        platform=platform,
        content_type=content_type,
        include_viral_outliers=include_viral_outliers,
    )


@router.get("/sql-analytics")
def get_sql_analytics() -> dict:
    pipeline_state.ensure_initialized()
    return get_sql_analytics_bundle()


@router.get("/export")
def export_dataset(format: str = Query(default="cleaned", pattern="^(cleaned|powerbi|verification)$")) -> FileResponse:
    pipeline_state.ensure_initialized()
    settings = get_settings()
    if format == "powerbi":
        path = resolve_project_path(settings.powerbi_export_path)
        filename = "powerbi_export.csv"
    elif format == "verification":
        path = resolve_project_path(settings.verification_10_path)
        filename = "verification_10_posts.csv"
    else:
        path = resolve_project_path(settings.cleaned_dataset_path)
        filename = "cleaned_posts.csv"

    if not path.exists():
        raise HTTPException(status_code=404, detail=f"Export file {filename} has not been generated yet.")
    return FileResponse(path=str(path), media_type="text/csv", filename=filename)
