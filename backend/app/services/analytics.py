"""SQL Analytical queries against Star Schema tables & views."""

from __future__ import annotations

from typing import Any

from app.config import Settings
from app.database import query_dicts


def get_engagement_patterns(
    platform: str | None = None,
    content_type: str | None = None,
    include_viral_outliers: bool = True,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Compute posting day, posting hour, heatmap, content type, platform, and tier breakdowns."""
    where_clauses = ["fp.is_deleted = 0"]
    params: list[Any] = []

    if platform and platform != "All":
        where_clauses.append("dp.platform_name = ?")
        params.append(platform)
    if content_type and content_type != "All":
        where_clauses.append("dc.content_type_name = ?")
        params.append(content_type)
    if not include_viral_outliers:
        where_clauses.append("fp.is_viral_outlier = 0")

    where_sql = "WHERE " + " AND ".join(where_clauses)
    p_tuple = tuple(params)

    by_day = query_dicts(
        f"""
        SELECT
            dt.post_day_num,
            dt.post_day_name,
            COUNT(*) AS total_posts,
            SUM(fp.views) AS total_views,
            SUM(fp.total_engagements) AS total_engagements,
            ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        {where_sql}
        GROUP BY dt.post_day_num, dt.post_day_name
        ORDER BY dt.post_day_num
        """,
        p_tuple,
        settings=settings,
    )

    by_hour = query_dicts(
        f"""
        SELECT
            dt.post_hour,
            dt.time_bucket,
            COUNT(*) AS total_posts,
            SUM(fp.views) AS total_views,
            SUM(fp.total_engagements) AS total_engagements,
            ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        {where_sql}
        GROUP BY dt.post_hour, dt.time_bucket
        ORDER BY dt.post_hour
        """,
        p_tuple,
        settings=settings,
    )

    day_hour_heatmap = query_dicts(
        f"""
        SELECT
            dt.post_day_num,
            dt.post_day_name,
            dt.post_hour,
            COUNT(*) AS post_count,
            ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        {where_sql}
        GROUP BY dt.post_day_num, dt.post_day_name, dt.post_hour
        ORDER BY dt.post_day_num, dt.post_hour
        """,
        p_tuple,
        settings=settings,
    )

    by_content_type = query_dicts(
        f"""
        SELECT
            dc.content_type_name AS content_type,
            COUNT(*) AS total_posts,
            SUM(fp.views) AS total_views,
            ROUND(AVG(fp.views), 1) AS avg_views,
            SUM(fp.total_engagements) AS total_engagements,
            ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct,
            SUM(fp.is_viral_outlier) AS viral_posts,
            RANK() OVER (
                ORDER BY AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END) DESC
            ) AS er_rank
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        {where_sql}
        GROUP BY dc.content_type_name
        ORDER BY avg_er_pct DESC
        """,
        p_tuple,
        settings=settings,
    )

    by_platform = query_dicts(
        f"""
        SELECT
            dp.platform_name AS platform,
            COUNT(*) AS total_posts,
            SUM(fp.views) AS total_views,
            SUM(fp.total_engagements) AS total_engagements,
            ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct,
            SUM(fp.is_viral_outlier) AS viral_posts
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        {where_sql}
        GROUP BY dp.platform_name
        ORDER BY avg_er_pct DESC
        """,
        p_tuple,
        settings=settings,
    )

    tier_distribution = query_dicts(
        f"""
        SELECT
            det.tier_name AS engagement_tier,
            COUNT(*) AS post_count,
            SUM(fp.views) AS total_views,
            ROUND(AVG(fp.engagement_rate_pct), 2) AS avg_er_pct
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        JOIN DIM_ENGAGEMENT_TIER det ON fp.tier_id = det.tier_id
        {where_sql}
        GROUP BY det.tier_id, det.tier_name
        ORDER BY det.tier_id
        """,
        p_tuple,
        settings=settings,
    )

    monthly_trend = query_dicts(
        f"""
        SELECT
            SUBSTR(dt.post_date, 1, 7) AS month,
            COUNT(*) AS total_posts,
            SUM(fp.views) AS total_views,
            SUM(fp.total_engagements) AS total_engagements,
            ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct
        FROM FACT_POSTS fp
        JOIN DIM_TIME dt ON fp.time_id = dt.time_id
        JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
        JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
        {where_sql}
        GROUP BY SUBSTR(dt.post_date, 1, 7)
        ORDER BY month
        """,
        p_tuple,
        settings=settings,
    )

    return {
        "by_day": by_day,
        "by_hour": by_hour,
        "day_hour_heatmap": day_hour_heatmap,
        "by_content_type": by_content_type,
        "by_platform": by_platform,
        "tier_distribution": tier_distribution,
        "monthly_trend": monthly_trend,
    }


def get_sql_analytics_bundle(settings: Settings | None = None) -> dict[str, Any]:
    """Execute live SQL views & window-function analytical queries."""
    summary_view = query_dicts("SELECT * FROM VW_ENGAGEMENT_SUMMARY", settings=settings)
    content_ranking = query_dicts("SELECT * FROM VW_CONTENT_TYPE_RANKING ORDER BY er_rank", settings=settings)
    outlier_impact = query_dicts("SELECT * FROM VW_VIRAL_OUTLIER_IMPACT", settings=settings)
    edge_cases_audit = query_dicts("SELECT * FROM VW_EDGE_CASES_AUDIT", settings=settings)

    top_posting_slots = query_dicts(
        """
        SELECT
            post_day_name,
            post_hour,
            time_bucket,
            total_posts,
            total_views,
            avg_er_pct,
            DENSE_RANK() OVER (ORDER BY avg_er_pct DESC) AS slot_rank
        FROM VW_BEST_POSTING_TIME
        WHERE total_posts >= 3
        ORDER BY avg_er_pct DESC
        LIMIT 12
        """,
        settings=settings,
    )

    top_viral_posts = query_dicts(
        """
        SELECT
            post_id,
            platform,
            content_type,
            title,
            post_day_name,
            post_hour,
            views,
            total_engagements,
            engagement_rate_pct,
            outlier_z_score
        FROM VW_ACTIVE_POSTS
        WHERE is_viral_outlier = 1
        ORDER BY engagement_rate_pct DESC, views DESC
        LIMIT 15
        """,
        settings=settings,
    )

    return {
        "execution_mode": "Live Relational SQL (SQLite Window Functions + Oracle-Compatible Views)",
        "summary_view": summary_view[0] if summary_view else {},
        "content_ranking": content_ranking,
        "top_posting_slots": top_posting_slots,
        "outlier_impact": outlier_impact,
        "edge_cases_audit": edge_cases_audit,
        "top_viral_posts": top_viral_posts,
    }
