"""Post search, filtering, pagination, and engagement formula detail routes."""

from __future__ import annotations

import math
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app.database import query_dicts
from app.schemas.engagement import PaginatedPostsResponse, PostDetailResponse, PostSummaryItem
from app.services.pipeline import pipeline_state

router = APIRouter(prefix="/api", tags=["Posts & Inspector"])

ALLOWED_SORT_COLUMNS = {
    "post_id": "fp.post_id",
    "published_at_iso": "fp.published_at_iso",
    "views": "fp.views",
    "total_engagements": "fp.total_engagements",
    "engagement_rate_pct": "fp.engagement_rate_pct",
    "outlier_z_score": "fp.outlier_z_score",
}


@router.get("/posts", response_model=PaginatedPostsResponse)
def list_posts(
    platform: str | None = Query(default=None),
    content_type: str | None = Query(default=None),
    engagement_tier: str | None = Query(default=None),
    edge_case: str | None = Query(default=None),
    include_deleted: bool = Query(default=False),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="engagement_rate_pct"),
    sort_dir: str = Query(default="desc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=5, le=100),
) -> PaginatedPostsResponse:
    pipeline_state.ensure_initialized()

    where_clauses: list[str] = []
    params: list[Any] = []

    if not include_deleted and edge_case != "deleted":
        where_clauses.append("fp.is_deleted = 0")

    if platform and platform != "All":
        where_clauses.append("dp.platform_name = ?")
        params.append(platform)
    if content_type and content_type != "All":
        where_clauses.append("dc.content_type_name = ?")
        params.append(content_type)
    if engagement_tier and engagement_tier != "All":
        where_clauses.append("det.tier_name = ?")
        params.append(engagement_tier)

    if edge_case == "zero_views":
        where_clauses.append("fp.is_zero_views = 1")
    elif edge_case == "deleted":
        where_clauses.append("fp.is_deleted = 1")
    elif edge_case == "viral_outlier":
        where_clauses.append("fp.is_viral_outlier = 1")

    if search and search.strip():
        q = f"%{search.strip()}%"
        where_clauses.append("(fp.post_id LIKE ? OR fp.title LIKE ? OR fp.channel_name LIKE ? OR fp.category LIKE ?)")
        params.extend([q, q, q, q])

    where_sql = ("WHERE " + " AND ".join(where_clauses)) if where_clauses else ""
    sort_col = ALLOWED_SORT_COLUMNS.get(sort_by, "fp.engagement_rate_pct")
    direction = "ASC" if sort_dir.lower() == "asc" else "DESC"

    base_join = """
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        JOIN DIM_ENGAGEMENT_TIER det ON fp.tier_id = det.tier_id
    """

    count_rows = query_dicts(f"SELECT COUNT(*) AS cnt {base_join} {where_sql}", tuple(params))
    total = int(count_rows[0]["cnt"]) if count_rows else 0
    total_pages = max(1, math.ceil(total / page_size))
    offset = (page - 1) * page_size

    rows = query_dicts(
        f"""
        SELECT
            fp.post_id,
            dp.platform_name AS platform,
            fp.channel_name,
            dc.content_type_name AS content_type,
            fp.category,
            fp.title,
            fp.published_at_iso,
            dt.post_day_name,
            dt.post_hour,
            dt.time_bucket,
            fp.views,
            fp.reach,
            fp.likes,
            fp.comments,
            fp.shares,
            fp.total_engagements,
            fp.engagement_rate_pct,
            det.tier_name AS engagement_tier,
            fp.is_zero_views,
            fp.is_deleted,
            fp.is_viral_outlier,
            fp.outlier_z_score
        {base_join}
        {where_sql}
        ORDER BY {sort_col} {direction}, fp.post_id ASC
        LIMIT ? OFFSET ?
        """,
        tuple(params + [page_size, offset]),
    )

    items = [PostSummaryItem(**row) for row in rows]
    return PaginatedPostsResponse(
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        items=items,
    )


@router.get("/posts/{post_id}", response_model=PostDetailResponse)
def get_post_detail(post_id: str) -> PostDetailResponse:
    pipeline_state.ensure_initialized()

    rows = query_dicts(
        """
        SELECT
            fp.*,
            dp.platform_name AS platform,
            dc.content_type_name AS content_type,
            det.tier_name AS engagement_tier,
            dt.post_day_name,
            dt.post_hour,
            dt.time_bucket
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        JOIN DIM_ENGAGEMENT_TIER det ON fp.tier_id = det.tier_id
        WHERE fp.post_id = ?
        """,
        (post_id,),
    )
    if not rows:
        raise HTTPException(status_code=404, detail=f"Post ID {post_id} was not found.")
    return PostDetailResponse(**rows[0])
