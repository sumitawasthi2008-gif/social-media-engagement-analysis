"""Executive summary, data-quality report, and 10-post manual verification routes."""

from __future__ import annotations

from fastapi import APIRouter

from app.schemas.engagement import DataQualityReport, ExecutiveSummaryResponse, Verification10Response
from app.services.pipeline import pipeline_state

router = APIRouter(prefix="/api", tags=["Metrics & Quality"])


@router.get("/summary", response_model=ExecutiveSummaryResponse)
def get_summary() -> ExecutiveSummaryResponse:
    pipeline_state.ensure_initialized()
    assert pipeline_state.summary is not None
    return pipeline_state.summary


@router.get("/data-quality", response_model=DataQualityReport)
def get_data_quality() -> DataQualityReport:
    pipeline_state.ensure_initialized()
    assert pipeline_state.quality_report is not None
    return pipeline_state.quality_report


@router.get("/verification-10", response_model=Verification10Response)
def get_verification_10() -> Verification10Response:
    pipeline_state.ensure_initialized()
    return pipeline_state.get_ten_post_verification()
