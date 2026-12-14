"""Data ingestion, schema validation, cleaning, and auditable data-quality reporting."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from app.schemas.engagement import DataQualityCheckItem, DataQualityReport


class DataValidationError(ValueError):
    """Raised when an uploaded CSV fails structural or safety validation."""


@dataclass
class CleaningOutput:
    cleaned_df: pd.DataFrame
    active_df: pd.DataFrame
    quality_report: DataQualityReport
    column_mapping: dict[str, str]


def _resolve_column(df: pd.DataFrame, configured_name: str, fallbacks: list[str]) -> str | None:
    lower_map = {str(col).strip().lower(): str(col) for col in df.columns}
    for cand in [configured_name] + fallbacks:
        if cand in df.columns:
            return cand
        key = cand.strip().lower()
        if key in lower_map:
            return lower_map[key]
    return None


def _normalize_text(series: pd.Series, mapping: dict[str, str], default_title: bool = True) -> tuple[pd.Series, int]:
    orig = series.fillna("Unknown").astype(str).str.strip()
    changed = 0
    out_vals: list[str] = []
    for val in orig:
        low = val.lower()
        if low in mapping:
            mapped = mapping[low]
        elif default_title and val:
            mapped = val
        else:
            mapped = "Unknown"
        if mapped != val:
            changed += 1
        out_vals.append(mapped)
    return pd.Series(out_vals, index=series.index), changed


def clean_and_validate_dataframe(
    raw_df: pd.DataFrame,
    dataset_name: str,
    config: dict[str, Any],
    batch_id: str | None = None,
) -> CleaningOutput:
    """Validate schema, clean anomalies, handle zero-views & deleted posts, and build DataQualityReport."""
    if raw_df is None or raw_df.empty:
        raise DataValidationError("The uploaded CSV is empty (0 rows). Please provide social media post records.")

    df = raw_df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    rows_before = int(len(df))
    col_count = int(len(df.columns))

    cols_cfg = config.get("columns", {})
    post_id_col = _resolve_column(df, cols_cfg.get("post_id", "post_id"), ["id", "video_id", "post_no"])
    platform_col = _resolve_column(df, cols_cfg.get("platform", "platform"), ["network", "channel_type", "source"])
    content_col = _resolve_column(df, cols_cfg.get("content_type", "content_type"), ["post_type", "media_type", "format"])
    pub_col = _resolve_column(df, cols_cfg.get("published_at", "published_at"), ["publish_time", "created_at", "date", "timestamp"])
    views_col = _resolve_column(df, cols_cfg.get("views", "views"), ["view_count", "impressions", "plays"])
    likes_col = _resolve_column(df, cols_cfg.get("likes", "likes"), ["like_count", "reactions"])
    comments_col = _resolve_column(df, cols_cfg.get("comments", "comments"), ["comment_count", "replies"])
    shares_col = _resolve_column(df, cols_cfg.get("shares", "shares"), ["share_count", "retweets", "reposts"])

    missing_req = []
    for req_name, resolved in [
        ("post_id", post_id_col),
        ("published_at", pub_col),
        ("views", views_col),
        ("likes", likes_col),
        ("comments", comments_col),
        ("shares", shares_col),
    ]:
        if not resolved:
            missing_req.append(req_name)

    if missing_req:
        raise DataValidationError(
            f"Schema mismatch: missing required column(s) {missing_req}. Found: {list(df.columns)[:15]}"
        )

    channel_col = _resolve_column(df, cols_cfg.get("channel_name", "channel_name"), ["creator", "account", "author"])
    category_col = _resolve_column(df, cols_cfg.get("category", "category"), ["topic", "niche", "genre"])
    title_col = _resolve_column(df, cols_cfg.get("title", "title"), ["caption", "post_title", "headline"])
    reach_col = _resolve_column(df, cols_cfg.get("reach", "reach"), ["unique_viewers", "impressions"])
    status_col = _resolve_column(df, cols_cfg.get("status", "status"), ["post_status", "state"])
    duration_col = _resolve_column(df, cols_cfg.get("duration_seconds", "duration_seconds"), ["duration", "video_length"])

    rename_map = {
        post_id_col: "post_id",
        pub_col: "published_at",
        views_col: "views",
        likes_col: "likes",
        comments_col: "comments",
        shares_col: "shares",
    }
    if platform_col:
        rename_map[platform_col] = "platform"
    if content_col:
        rename_map[content_col] = "content_type"
    if channel_col:
        rename_map[channel_col] = "channel_name"
    if category_col:
        rename_map[category_col] = "category"
    if title_col:
        rename_map[title_col] = "title"
    if reach_col:
        rename_map[reach_col] = "reach"
    if status_col:
        rename_map[status_col] = "status"
    if duration_col:
        rename_map[duration_col] = "duration_seconds"

    df = df.rename(columns={k: v for k, v in rename_map.items() if k is not None})
    column_mapping = {v: str(k) for k, v in rename_map.items() if k is not None}

    if "platform" not in df.columns:
        df["platform"] = "YouTube"
    if "content_type" not in df.columns:
        df["content_type"] = "Video"
    if "channel_name" not in df.columns:
        df["channel_name"] = "Creator Channel"
    if "category" not in df.columns:
        df["category"] = "Sports & Entertainment"
    if "title" not in df.columns:
        df["title"] = df["post_id"].astype(str)
    if "reach" not in df.columns:
        df["reach"] = df["views"]
    if "status" not in df.columns:
        df["status"] = "Published"
    if "duration_seconds" not in df.columns:
        df["duration_seconds"] = 0

    cleaning_ops: list[str] = []
    warnings: list[str] = []
    cleaning_cfg = config.get("cleaning", {})

    # 1. Count initial missing cells before cleaning
    initial_missing = int(df.isna().sum().sum())

    # 2. Drop exact duplicate rows
    exact_dup_mask = df.duplicated(keep="first")
    exact_dup_count = int(exact_dup_mask.sum())
    if exact_dup_count > 0 and cleaning_cfg.get("drop_exact_duplicates", True):
        df = df.loc[~exact_dup_mask].copy()
        cleaning_ops.append(f"Removed {exact_dup_count} exact duplicate row(s).")
    else:
        cleaning_ops.append("Checked exact duplicates (0 exact duplicate rows dropped).")

    # 3. Handle duplicate post_ids
    df["post_id"] = df["post_id"].astype(str).str.strip()
    id_dup_mask = df.duplicated(subset=["post_id"], keep="first")
    dup_post_ids = int(id_dup_mask.sum())
    if dup_post_ids > 0 and cleaning_cfg.get("drop_duplicate_post_ids", True):
        df = df.loc[~id_dup_mask].copy()
        cleaning_ops.append(f"Deduplicated {dup_post_ids} duplicate post_id collision(s), keeping first occurrence.")

    # 4. Normalize platform & content_type text casing
    plat_map = cleaning_cfg.get("platform_normalization", {})
    ct_map = cleaning_cfg.get("content_type_normalization", {})
    df["platform"], plat_norm_cnt = _normalize_text(df["platform"], plat_map)
    df["content_type"], ct_norm_cnt = _normalize_text(df["content_type"], ct_map)
    normalized_text_count = plat_norm_cnt + ct_norm_cnt
    if normalized_text_count > 0:
        cleaning_ops.append(
            f"Standardized {normalized_text_count} inconsistent platform/content_type label(s) ({plat_norm_cnt} platform, {ct_norm_cnt} content type)."
        )

    df["channel_name"] = df["channel_name"].fillna("Unknown Channel").astype(str).str.strip().replace("", "Unknown Channel")
    df["category"] = df["category"].fillna("General").astype(str).str.strip().replace("", "General")
    df["title"] = df["title"].fillna("Untitled Post").astype(str).str.strip()
    df["status"] = df["status"].fillna("Published").astype(str).str.strip()

    # 5. Validate & parse timestamps
    parsed_ts = pd.to_datetime(df["published_at"], errors="coerce")
    invalid_ts_mask = parsed_ts.isna()
    invalid_ts_count = int(invalid_ts_mask.sum())
    if invalid_ts_count > 0:
        df = df.loc[~invalid_ts_mask].copy()
        parsed_ts = parsed_ts.loc[df.index]
        cleaning_ops.append(f"Removed {invalid_ts_count} row(s) with unparseable published_at timestamps.")
    df["published_dt"] = parsed_ts

    # 6. Coerce numeric metrics & detect invalid / negative rows
    numeric_cols = ["views", "reach", "likes", "comments", "shares", "duration_seconds"]
    invalid_numeric_count = 0
    for col in numeric_cols:
        before_na = int(df[col].isna().sum())
        coerced = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
        after_na = int(coerced.isna().sum())
        invalid_numeric_count += max(0, after_na - before_na)
        df[col] = coerced

    if invalid_numeric_count > 0:
        cleaning_ops.append(f"Coerced {invalid_numeric_count} non-numeric or infinite metric cell(s) to NaN.")

    # Impute missing reach from views; impute missing likes/comments/shares/duration with 0
    df["views"] = df["views"].fillna(0)
    df["reach"] = df["reach"].fillna(df["views"])
    for col in ["likes", "comments", "shares", "duration_seconds"]:
        na_cnt = int(df[col].isna().sum())
        if na_cnt > 0:
            df[col] = df[col].fillna(0)

    # Check & remove negative metric rows
    neg_mask = (df["views"] < 0) | (df["likes"] < 0) | (df["comments"] < 0) | (df["shares"] < 0)
    negative_rows = int(neg_mask.sum())
    if negative_rows > 0 and cleaning_cfg.get("drop_negative_metrics", True):
        df = df.loc[~neg_mask].copy()
        cleaning_ops.append(f"Removed {negative_rows} row(s) containing negative views or engagement counts.")

    for col in numeric_cols:
        df[col] = df[col].round().astype("int64")

    if df.empty:
        raise DataValidationError("No valid rows remained after cleaning invalid timestamps and negative metrics.")

    # 7. Identify Deleted Posts (status == Deleted or '[deleted]' in title)
    status_lower = df["status"].str.lower()
    title_lower = df["title"].str.lower()
    is_deleted = (
        status_lower.isin(["deleted", "removed", "archived", "unavailable"])
        | title_lower.str.contains(r"\[deleted", regex=True)
    )
    df["is_deleted"] = is_deleted.astype(int)
    deleted_posts_count = int(df["is_deleted"].sum())
    if deleted_posts_count > 0:
        cleaning_ops.append(
            f"Flagged {deleted_posts_count} deleted/removed post(s) and excluded them from active engagement KPIs."
        )

    # 8. Identify Zero-View Posts (excluding deleted or across cleaned)
    df["is_zero_views"] = (df["views"] == 0).astype(int)
    zero_view_posts = int(((df["is_zero_views"] == 1) & (df["is_deleted"] == 0)).sum())
    if zero_view_posts > 0:
        cleaning_ops.append(
            f"Retained {zero_view_posts} active zero-view post(s) with ZeroDivisionError guard (ER = 0.00%)."
        )

    df = df.sort_values("published_dt", kind="mergesort").reset_index(drop=True)
    active_df = df.loc[df["is_deleted"] == 0].copy().reset_index(drop=True)

    if active_df.empty:
        raise DataValidationError("All posts in the dataset were marked as Deleted; no active posts remain.")

    rows_after = int(len(df))
    active_count = int(len(active_df))

    if (
        exact_dup_count > 0
        or dup_post_ids > 0
        or initial_missing > 0
        or negative_rows > 0
        or invalid_ts_count > 0
        or deleted_posts_count > 0
        or zero_view_posts > 0
    ):
        warnings.append(
            "Injected/raw anomalies detected and handled during ingestion (duplicates, missing values, negative metrics, deleted posts, and zero-view edge cases)."
        )

    status = "WARNING" if warnings else "PASS"
    min_dt = df["published_dt"].min().strftime("%Y-%m-%d")
    max_dt = df["published_dt"].max().strftime("%Y-%m-%d")
    date_range = f"{min_dt} to {max_dt}"

    checks = [
        DataQualityCheckItem(check="Total Raw Rows", result=rows_before, detail="Input CSV records prior to cleaning"),
        DataQualityCheckItem(check="Exact Duplicate Rows", result=exact_dup_count, detail="100% identical rows removed"),
        DataQualityCheckItem(check="Duplicate post_id Rows", result=dup_post_ids, detail="Conflicting duplicate IDs resolved"),
        DataQualityCheckItem(check="Missing Values Detected", result=initial_missing, detail="Null cells imputed or cleaned"),
        DataQualityCheckItem(check="Negative Metric Rows", result=negative_rows, detail="Rows with negative views/likes/comments dropped"),
        DataQualityCheckItem(check="Invalid Timestamp Rows", result=invalid_ts_count, detail="Rows with unparseable dates dropped"),
        DataQualityCheckItem(check="Normalized Text Labels", result=normalized_text_count, detail="Platform/content type casing standardized"),
        DataQualityCheckItem(check="Deleted Posts Flagged", result=deleted_posts_count, detail="Excluded from active KPI rankings"),
        DataQualityCheckItem(check="Zero-View Active Posts", result=zero_view_posts, detail="Handled safely with ER = 0.0%"),
        DataQualityCheckItem(check="Clean Rows Total", result=rows_after, detail="Validated rows stored in warehouse"),
        DataQualityCheckItem(check="Active Posts for KPIs", result=active_count, detail="Published non-deleted posts"),
    ]

    resolved_batch_id = batch_id or f"batch-{uuid.uuid4().hex[:10]}"

    report = DataQualityReport(
        batch_id=resolved_batch_id,
        dataset_name=dataset_name,
        status=status,
        rows_before_cleaning=rows_before,
        rows_after_cleaning=rows_after,
        active_posts_count=active_count,
        exact_duplicate_rows=exact_dup_count,
        duplicate_post_ids=dup_post_ids,
        missing_values_count=initial_missing,
        invalid_numeric_values=invalid_numeric_count,
        negative_metrics_rows=negative_rows,
        invalid_timestamps_rows=invalid_ts_count,
        zero_view_posts=zero_view_posts,
        deleted_posts_count=deleted_posts_count,
        viral_outlier_posts=0,  # Populated after outlier detection
        normalized_text_count=normalized_text_count,
        column_count=col_count,
        date_range=date_range,
        checks=checks,
        cleaning_operations=cleaning_ops,
        warnings=warnings,
    )

    return CleaningOutput(
        cleaned_df=df,
        active_df=active_df,
        quality_report=report,
        column_mapping=column_mapping,
    )
