"""Feature engineering for temporal posting slots and engagement KPIs."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def assign_time_bucket(hour: int) -> str:
    if 0 <= hour <= 5:
        return "Late Night (00-05)"
    if 6 <= hour <= 11:
        return "Morning (06-11)"
    if 12 <= hour <= 17:
        return "Afternoon (12-17)"
    return "Evening (18-23)"


def compute_engagement_rate_pct(views: np.ndarray, total_engagements: np.ndarray) -> np.ndarray:
    """Primary documented Engagement Rate (%) = ((likes + comments + shares) / views) * 100.
    Guarded safely for zero views -> 0.0.
    """
    return np.where(views > 0, np.round((total_engagements / np.where(views > 0, views, 1)) * 100.0, 4), 0.0)


def engineer_features(df: pd.DataFrame, config: dict[str, Any]) -> pd.DataFrame:
    """Compute temporal features, engagement totals, and safe engagement rates."""
    out = df.copy()
    dt = pd.to_datetime(out["published_dt"])

    out["published_at_iso"] = dt.dt.strftime("%Y-%m-%dT%H:%M:%S")
    out["post_date"] = dt.dt.strftime("%Y-%m-%d")
    out["post_year"] = dt.dt.year.astype(int)
    out["post_month"] = dt.dt.month.astype(int)
    out["post_day_num"] = dt.dt.weekday.astype(int)  # 0=Monday .. 6=Sunday
    out["post_day_name"] = out["post_day_num"].map(lambda d: DAY_NAMES[int(d)])
    out["post_hour"] = dt.dt.hour.astype(int)
    out["is_weekend"] = (out["post_day_num"] >= 5).astype(int)
    out["is_prime_time"] = ((out["post_hour"] >= 18) & (out["post_hour"] <= 21)).astype(int)

    # Deterministic dimension surrogate key YYYYMMDDHH
    out["time_id"] = (
        out["post_year"] * 1000000
        + out["post_month"] * 10000
        + dt.dt.day.astype(int) * 100
        + out["post_hour"]
    ).astype("int64")

    hours = out["post_hour"].to_numpy()
    out["time_bucket"] = np.select(
        [
            (hours >= 0) & (hours <= 5),
            (hours >= 6) & (hours <= 11),
            (hours >= 12) & (hours <= 17),
        ],
        [
            "Late Night (00-05)",
            "Morning (06-11)",
            "Afternoon (12-17)",
        ],
        default="Evening (18-23)",
    )

    views = out["views"].to_numpy(dtype=np.float64)
    reach = out["reach"].to_numpy(dtype=np.float64)
    likes = out["likes"].to_numpy(dtype=np.float64)
    comments = out["comments"].to_numpy(dtype=np.float64)
    shares = out["shares"].to_numpy(dtype=np.float64)

    total_eng = (likes + comments + shares).astype("int64")
    out["total_engagements"] = total_eng

    weights = config.get("engagement_formula", {}).get("weighted_score_weights", {})
    w_like = float(weights.get("like", 1.0))
    w_comment = float(weights.get("comment", 2.0))
    w_share = float(weights.get("share", 3.0))
    out["weighted_engagement_score"] = np.round(likes * w_like + comments * w_comment + shares * w_share, 2)

    out["engagement_rate_pct"] = compute_engagement_rate_pct(views, total_eng.astype(np.float64))
    out["er_by_reach_pct"] = compute_engagement_rate_pct(reach, total_eng.astype(np.float64))

    return out
