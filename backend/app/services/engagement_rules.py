"""Viral outlier detection, engagement tier classification, and 10-post verification."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from app.schemas.engagement import Verification10Response, VerificationPostItem


def apply_engagement_classification(
    df: pd.DataFrame,
    config: dict[str, Any],
    iqr_multiplier: float | None = None,
    robust_z_threshold: float | None = None,
    viral_er_min_pct: float | None = None,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Detect viral outlier posts via IQR + Robust MAD Z-score and assign engagement tiers."""
    out = df.copy()
    outlier_cfg = config.get("outlier_detection", {})
    tier_cfg = config.get("engagement_tiers", {})

    iqr_mult = float(iqr_multiplier if iqr_multiplier is not None else outlier_cfg.get("iqr_multiplier", 1.5))
    z_thresh = float(robust_z_threshold if robust_z_threshold is not None else outlier_cfg.get("robust_z_threshold", 3.5))
    viral_er_min = float(viral_er_min_pct if viral_er_min_pct is not None else outlier_cfg.get("viral_engagement_rate_min_pct", 10.0))
    min_views_viral = int(outlier_cfg.get("min_views_for_viral_er", 5000))

    avg_min = float(tier_cfg.get("average_min_pct", 2.0))
    high_min = float(tier_cfg.get("high_min_pct", 5.0))
    viral_min = float(tier_cfg.get("viral_min_pct", viral_er_min))

    active_mask = (out["is_deleted"] == 0) & (out["is_zero_views"] == 0)
    active_views = out.loc[active_mask, "views"].to_numpy(dtype=np.float64)
    active_er = out.loc[active_mask, "engagement_rate_pct"].to_numpy(dtype=np.float64)

    if len(active_views) >= 4:
        q1_v, q3_v = np.percentile(active_views, [25, 75])
        iqr_v = max(float(q3_v - q1_v), 1.0)
        views_iqr_fence = float(q3_v + iqr_mult * iqr_v)
        views_extreme_fence = float(q3_v + 3.0 * iqr_v)

        med_v = float(np.median(active_views))
        mad_v = max(float(np.median(np.abs(active_views - med_v))) * 1.4826, 1.0)

        med_er = float(np.median(active_er))
        mad_er = max(float(np.median(np.abs(active_er - med_er))) * 1.4826, 0.25)
    else:
        views_iqr_fence = 100000.0
        views_extreme_fence = 200000.0
        med_v, mad_v = 10000.0, 5000.0
        med_er, mad_er = 4.0, 1.5

    views_all = out["views"].to_numpy(dtype=np.float64)
    er_all = out["engagement_rate_pct"].to_numpy(dtype=np.float64)

    z_views = np.maximum(0.0, (views_all - med_v) / mad_v)
    z_er = np.maximum(0.0, (er_all - med_er) / mad_er)
    combined_z = np.round(np.sqrt(0.6 * np.square(z_views) + 0.4 * np.square(z_er)), 3)

    is_viral_outlier = (
        (out["is_deleted"] == 0)
        & (out["is_zero_views"] == 0)
        & (
            ((views_all > views_extreme_fence) & (combined_z >= z_thresh))
            | ((views_all >= min_views_viral) & (er_all >= viral_er_min) & (combined_z >= z_thresh))
        )
    ).astype(int)

    out["outlier_z_score"] = combined_z
    out["is_viral_outlier"] = is_viral_outlier

    # Engagement Tier Assignment
    conditions = [
        out["is_deleted"] == 1,
        out["is_zero_views"] == 1,
        (out["is_viral_outlier"] == 1) | (out["engagement_rate_pct"] >= viral_min),
        out["engagement_rate_pct"] >= high_min,
        out["engagement_rate_pct"] >= avg_min,
    ]
    choices = ["Deleted", "Zero-View", "Viral", "High", "Average"]
    out["engagement_tier"] = np.select(conditions, choices, default="Low")

    tier_id_map = {
        "Low": 1,
        "Average": 2,
        "High": 3,
        "Viral": 4,
        "Zero-View": 5,
        "Deleted": 6,
    }
    out["tier_id"] = out["engagement_tier"].map(tier_id_map).astype(int)

    # Human-readable explanations
    reasons: list[str] = []
    breakdowns: list[str] = []
    for row in out.itertuples(index=False):
        if row.is_deleted == 1:
            reasons.append("Post marked Deleted/Removed; excluded from active KPIs.")
        elif row.is_zero_views == 1:
            reasons.append("Zero views (views=0); guarded against division by zero (ER=0.00%).")
        elif row.is_viral_outlier == 1:
            reasons.append(
                f"Statistical viral outlier: {row.views:,} views (fence {views_extreme_fence:,.0f}) "
                f"and {row.engagement_rate_pct:.2f}% ER (Z={row.outlier_z_score:.2f})."
            )
        else:
            reasons.append("Within normal distribution bounds.")

        if row.views > 0:
            breakdowns.append(
                f"({row.likes:,} + {row.comments:,} + {row.shares:,}) / {row.views:,} * 100 = {row.engagement_rate_pct:.4f}%"
            )
        else:
            breakdowns.append("Views = 0 -> guarded ER = 0.0000%")

    out["outlier_reason"] = reasons
    out["formula_breakdown"] = breakdowns

    meta = {
        "iqr_multiplier": iqr_mult,
        "robust_z_threshold": z_thresh,
        "viral_er_min_pct": viral_er_min,
        "views_iqr_fence": round(views_iqr_fence, 2),
        "views_extreme_fence": round(views_extreme_fence, 2),
        "median_views": round(med_v, 2),
        "median_er_pct": round(med_er, 4),
    }
    return out, meta


def verify_ten_posts(ver_df: pd.DataFrame) -> Verification10Response:
    """Recompute and verify engagement rate for 10 audit posts against hand-computed values."""
    items: list[VerificationPostItem] = []
    passed = 0

    for row in ver_df.itertuples(index=False):
        views = int(row.views)
        likes = int(row.likes)
        comments = int(row.comments)
        shares = int(row.shares)
        comp_tot = likes + comments + shares
        comp_er = round((comp_tot / views) * 100.0, 4) if views > 0 else 0.0

        exp_tot = int(row.expected_total_engagements)
        exp_er = round(float(row.expected_engagement_rate_pct), 4)
        matched = (comp_tot == exp_tot) and (abs(comp_er - exp_er) < 1e-4)
        if matched:
            passed += 1

        if views == 0:
            note = "Zero-views edge case (division-by-zero guarded)"
            formula_txt = f"({likes} + {comments} + {shares}) / 0 -> 0.0000%"
        elif comp_er >= 10.0:
            note = "Viral outlier post (>=10% ER)"
            formula_txt = f"({likes:,} + {comments:,} + {shares:,}) / {views:,} * 100 = {comp_er:.4f}%"
        else:
            note = "Standard published post"
            formula_txt = f"({likes:,} + {comments:,} + {shares:,}) / {views:,} * 100 = {comp_er:.4f}%"

        items.append(
            VerificationPostItem(
                post_id=str(row.post_id),
                platform=str(row.platform),
                content_type=str(row.content_type),
                published_at=str(row.published_at),
                views=views,
                likes=likes,
                comments=comments,
                shares=shares,
                expected_total_engagements=exp_tot,
                computed_total_engagements=comp_tot,
                expected_engagement_rate_pct=exp_er,
                computed_engagement_rate_pct=comp_er,
                formula_text=formula_txt,
                edge_case_note=note,
                matches=matched,
            )
        )

    return Verification10Response(
        formula_documented="Engagement Rate (%) = ((Likes + Comments + Shares) / Views) * 100  [with Views = 0 -> 0.0000%]",
        total_checked=len(items),
        passed_count=passed,
        all_matched=(passed == len(items) and len(items) > 0),
        items=items,
    )
