"""Evaluation, best posting time discovery, content-type ranking, and insights summary."""

from __future__ import annotations

import pandas as pd

from app.schemas.engagement import (
    DataQualityReport,
    ExecutiveSummaryResponse,
    InsightsSummary,
    OutlierImpactComparison,
)


def _format_hour(h: int) -> str:
    suffix = "AM" if h < 12 else "PM"
    disp = h % 12
    if disp == 0:
        disp = 12
    return f"{h:02d}:00 ({disp} {suffix})"


def build_executive_summary(
    scored_df: pd.DataFrame,
    quality: DataQualityReport,
    dataset_name: str,
    db_mode: str,
    active_params: dict,
    include_viral_outliers: bool = True,
) -> ExecutiveSummaryResponse:
    """Compute core KPIs, best posting day/hour, top content type, and factual insights."""
    active_all = scored_df.loc[scored_df["is_deleted"] == 0].copy()
    non_zero = active_all.loc[active_all["is_zero_views"] == 0].copy()

    if include_viral_outliers:
        analysis_df = active_all
        analysis_non_zero = non_zero
    else:
        analysis_df = active_all.loc[active_all["is_viral_outlier"] == 0].copy()
        analysis_non_zero = non_zero.loc[non_zero["is_viral_outlier"] == 0].copy()

    if analysis_non_zero.empty:
        analysis_non_zero = non_zero
        analysis_df = active_all

    total_active = int(len(analysis_df))
    total_views = int(analysis_df["views"].sum())
    total_eng = int(analysis_df["total_engagements"].sum())
    avg_er = round(float(analysis_non_zero["engagement_rate_pct"].mean()), 2) if not analysis_non_zero.empty else 0.0
    med_er = round(float(analysis_non_zero["engagement_rate_pct"].median()), 2) if not analysis_non_zero.empty else 0.0
    weighted_er = round((total_eng / total_views) * 100.0, 2) if total_views > 0 else 0.0

    # Outlier impact comparison (always computed on full non-deleted active dataset)
    no_outliers = non_zero.loc[non_zero["is_viral_outlier"] == 0]
    with_mean_er = round(float(non_zero["engagement_rate_pct"].mean()), 2) if not non_zero.empty else 0.0
    without_mean_er = round(float(no_outliers["engagement_rate_pct"].mean()), 2) if not no_outliers.empty else with_mean_er
    overall_med_er = round(float(non_zero["engagement_rate_pct"].median()), 2) if not non_zero.empty else 0.0
    with_avg_views = round(float(active_all["views"].mean()), 1) if not active_all.empty else 0.0
    without_avg_views = round(float(no_outliers["views"].mean()), 1) if not no_outliers.empty else with_avg_views

    viral_df = active_all.loc[active_all["is_viral_outlier"] == 1]
    viral_count = int(len(viral_df))
    all_views_sum = int(active_all["views"].sum())
    viral_views_share = round((float(viral_df["views"].sum()) / all_views_sum) * 100.0, 2) if all_views_sum > 0 else 0.0

    outlier_impact = OutlierImpactComparison(
        with_outliers_mean_er_pct=with_mean_er,
        without_outliers_mean_er_pct=without_mean_er,
        overall_median_er_pct=overall_med_er,
        with_outliers_avg_views=with_avg_views,
        without_outliers_avg_views=without_avg_views,
        viral_outlier_count=viral_count,
        viral_views_share_pct=viral_views_share,
    )

    # Best posting day
    by_day = (
        analysis_non_zero.groupby("post_day_name", as_index=False)
        .agg(avg_er=("engagement_rate_pct", "mean"), posts=("post_id", "count"))
        .sort_values("avg_er", ascending=False)
    )
    best_day = str(by_day.iloc[0]["post_day_name"]) if not by_day.empty else "Saturday"
    best_day_er = round(float(by_day.iloc[0]["avg_er"]), 2) if not by_day.empty else 0.0

    # Best posting hour
    by_hour = (
        analysis_non_zero.groupby("post_hour", as_index=False)
        .agg(avg_er=("engagement_rate_pct", "mean"), posts=("post_id", "count"))
        .sort_values("avg_er", ascending=False)
    )
    best_hour = int(by_hour.iloc[0]["post_hour"]) if not by_hour.empty else 19
    best_hour_er = round(float(by_hour.iloc[0]["avg_er"]), 2) if not by_hour.empty else 0.0
    best_hour_label = _format_hour(best_hour)

    # Best (day, hour) slot with at least 3 posts
    slot_grp = (
        analysis_non_zero.groupby(["post_day_name", "post_hour"], as_index=False)
        .agg(avg_er=("engagement_rate_pct", "mean"), posts=("post_id", "count"))
    )
    valid_slots = slot_grp.loc[slot_grp["posts"] >= 3]
    if valid_slots.empty:
        valid_slots = slot_grp
    top_slot = valid_slots.sort_values("avg_er", ascending=False).iloc[0]
    best_slot = f"{top_slot['post_day_name']} at {_format_hour(int(top_slot['post_hour']))} ({float(top_slot['avg_er']):.2f}% ER)"

    # Top content type ranked
    by_ct = (
        analysis_non_zero.groupby("content_type", as_index=False)
        .agg(avg_er=("engagement_rate_pct", "mean"), total_views=("views", "sum"), posts=("post_id", "count"))
        .sort_values("avg_er", ascending=False)
    )
    top_ct = str(by_ct.iloc[0]["content_type"]) if not by_ct.empty else "Short-Form Video"
    top_ct_er = round(float(by_ct.iloc[0]["avg_er"]), 2) if not by_ct.empty else 0.0
    runner_up_ct = str(by_ct.iloc[1]["content_type"]) if len(by_ct) > 1 else top_ct
    runner_up_er = round(float(by_ct.iloc[1]["avg_er"]), 2) if len(by_ct) > 1 else top_ct_er

    # Top platform
    by_plat = (
        analysis_non_zero.groupby("platform", as_index=False)
        .agg(avg_er=("engagement_rate_pct", "mean"), total_views=("views", "sum"))
        .sort_values("avg_er", ascending=False)
    )
    top_plat = str(by_plat.iloc[0]["platform"]) if not by_plat.empty else "YouTube"
    top_plat_er = round(float(by_plat.iloc[0]["avg_er"]), 2) if not by_plat.empty else 0.0

    insights = InsightsSummary(
        volume_and_reach_insight=(
            f"Analyzed {total_active:,} active posts generating {total_views:,} total views and "
            f"{total_eng:,} interactions (mean ER {avg_er:.2f}%, median ER {med_er:.2f}%)."
        ),
        best_posting_time_insight=(
            f"{best_day} is the highest-performing posting day ({best_day_er:.2f}% avg ER) and "
            f"{best_hour_label} is the peak hour ({best_hour_er:.2f}% avg ER). Optimal slot: {best_slot}."
        ),
        content_type_ranking_insight=(
            f"{top_ct} ranks #1 with {top_ct_er:.2f}% avg ER, followed by {runner_up_ct} ({runner_up_er:.2f}% avg ER)."
        ),
        viral_outlier_insight=(
            f"{viral_count} statistical viral outlier post(s) contribute {viral_views_share:.2f}% of all views "
            f"and lift mean ER from {without_mean_er:.2f}% (without outliers) to {with_mean_er:.2f}% (with outliers)."
        ),
        platform_insight=(
            f"{top_plat} leads engagement efficiency at {top_plat_er:.2f}% avg ER across published content."
        ),
        data_quality_insight=(
            f"Data quality status {quality.status}: {quality.rows_before_cleaning:,} raw rows cleaned to "
            f"{quality.rows_after_cleaning:,} valid rows ({quality.exact_duplicate_rows} exact dups, "
            f"{quality.deleted_posts_count} deleted excluded, {quality.zero_view_posts} zero-view guarded)."
        ),
    )

    return ExecutiveSummaryResponse(
        batch_id=quality.batch_id,
        dataset_name=dataset_name,
        db_mode=db_mode,
        total_active_posts=total_active,
        total_views=total_views,
        total_engagements=total_eng,
        avg_engagement_rate_pct=avg_er,
        median_engagement_rate_pct=med_er,
        weighted_avg_engagement_rate_pct=weighted_er,
        zero_view_posts=quality.zero_view_posts,
        deleted_posts_excluded=quality.deleted_posts_count,
        viral_outlier_posts=viral_count,
        best_posting_day=best_day,
        best_posting_day_er_pct=best_day_er,
        best_posting_hour=best_hour,
        best_posting_hour_label=best_hour_label,
        best_posting_hour_er_pct=best_hour_er,
        best_day_hour_slot=best_slot,
        top_content_type=top_ct,
        top_content_type_er_pct=top_ct_er,
        top_platform=top_plat,
        outlier_impact=outlier_impact,
        insights=insights,
        active_params=active_params,
    )
