"""Pydantic schemas for Social Media Engagement Analysis API."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class DataQualityCheckItem(BaseModel):
    check: str
    result: int | float | str
    detail: str


class DataQualityReport(BaseModel):
    batch_id: str
    dataset_name: str
    status: Literal["PASS", "WARNING", "FAIL"]
    rows_before_cleaning: int
    rows_after_cleaning: int
    active_posts_count: int
    exact_duplicate_rows: int
    duplicate_post_ids: int
    missing_values_count: int
    invalid_numeric_values: int
    negative_metrics_rows: int
    invalid_timestamps_rows: int
    zero_view_posts: int
    deleted_posts_count: int
    viral_outlier_posts: int
    normalized_text_count: int
    column_count: int
    date_range: str
    checks: list[DataQualityCheckItem]
    cleaning_operations: list[str]
    warnings: list[str] = Field(default_factory=list)


class ProcessPipelineRequest(BaseModel):
    source: Literal["demo", "uploaded"] = "demo"
    include_viral_outliers: bool = True
    iqr_multiplier: float = Field(default=1.5, ge=1.0, le=5.0)
    robust_z_threshold: float = Field(default=3.5, ge=2.0, le=8.0)
    viral_er_min_pct: float = Field(default=10.0, ge=3.0, le=50.0)


class InsightsSummary(BaseModel):
    volume_and_reach_insight: str
    best_posting_time_insight: str
    content_type_ranking_insight: str
    viral_outlier_insight: str
    platform_insight: str
    data_quality_insight: str


class OutlierImpactComparison(BaseModel):
    with_outliers_mean_er_pct: float
    without_outliers_mean_er_pct: float
    overall_median_er_pct: float
    with_outliers_avg_views: float
    without_outliers_avg_views: float
    viral_outlier_count: int
    viral_views_share_pct: float


class ExecutiveSummaryResponse(BaseModel):
    batch_id: str
    dataset_name: str
    db_mode: str
    total_active_posts: int
    total_views: int
    total_engagements: int
    avg_engagement_rate_pct: float
    median_engagement_rate_pct: float
    weighted_avg_engagement_rate_pct: float
    zero_view_posts: int
    deleted_posts_excluded: int
    viral_outlier_posts: int
    best_posting_day: str
    best_posting_day_er_pct: float
    best_posting_hour: int
    best_posting_hour_label: str
    best_posting_hour_er_pct: float
    best_day_hour_slot: str
    top_content_type: str
    top_content_type_er_pct: float
    top_platform: str
    outlier_impact: OutlierImpactComparison
    insights: InsightsSummary
    active_params: dict[str, Any]


class PostSummaryItem(BaseModel):
    post_id: str
    platform: str
    channel_name: str
    content_type: str
    category: str
    title: str
    published_at_iso: str
    post_day_name: str
    post_hour: int
    time_bucket: str
    views: int
    reach: int
    likes: int
    comments: int
    shares: int
    total_engagements: int
    engagement_rate_pct: float
    engagement_tier: Literal["Low", "Average", "High", "Viral", "Zero-View", "Deleted"]
    is_zero_views: int
    is_deleted: int
    is_viral_outlier: int
    outlier_z_score: float


class PostDetailResponse(PostSummaryItem):
    batch_id: str
    er_by_reach_pct: float
    weighted_engagement_score: float
    duration_seconds: int
    outlier_reason: str
    formula_breakdown: str


class PaginatedPostsResponse(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int
    items: list[PostSummaryItem]


class VerificationPostItem(BaseModel):
    post_id: str
    platform: str
    content_type: str
    published_at: str
    views: int
    likes: int
    comments: int
    shares: int
    expected_total_engagements: int
    computed_total_engagements: int
    expected_engagement_rate_pct: float
    computed_engagement_rate_pct: float
    formula_text: str
    edge_case_note: str
    matches: bool


class Verification10Response(BaseModel):
    formula_documented: str
    total_checked: int
    passed_count: int
    all_matched: bool
    items: list[VerificationPostItem]


class UploadResponse(BaseModel):
    filename: str
    rows_detected: int
    columns_detected: int
    preview_rows: list[dict[str, Any]]
    schema_valid: bool
    validation_messages: list[str]
    summary: ExecutiveSummaryResponse
    data_quality: DataQualityReport
