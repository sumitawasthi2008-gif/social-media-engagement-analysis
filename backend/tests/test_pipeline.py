"""Comprehensive Pytest unit, edge-case, SQL, and FastAPI tests for Project 24."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import load_dataset_config  # noqa: E402
from app.main import app  # noqa: E402
from app.services.data_cleaning import DataValidationError, clean_and_validate_dataframe  # noqa: E402
from app.services.engagement_rules import apply_engagement_classification, verify_ten_posts  # noqa: E402
from app.services.feature_engineering import engineer_features  # noqa: E402
from app.services.pipeline import pipeline_state  # noqa: E402


def test_zero_views_deleted_viral_and_anomalies_cleaning():
    config = load_dataset_config()
    raw = pd.DataFrame(
        [
            # Normal post
            {
                "post_id": "P-1",
                "platform": "youtube",
                "content_type": "shorts",
                "published_at": "2026-03-14 19:00:00",
                "views": 10000,
                "likes": 500,
                "comments": 100,
                "shares": 50,
                "status": "Published",
                "title": "Normal Highlight",
            },
            # Exact duplicate of P-1
            {
                "post_id": "P-1",
                "platform": "youtube",
                "content_type": "shorts",
                "published_at": "2026-03-14 19:00:00",
                "views": 10000,
                "likes": 500,
                "comments": 100,
                "shares": 50,
                "status": "Published",
                "title": "Normal Highlight",
            },
            # Zero-views post (must not raise ZeroDivisionError)
            {
                "post_id": "P-2",
                "platform": "Instagram",
                "content_type": "Short-Form Video",
                "published_at": "2026-03-14 20:00:00",
                "views": 0,
                "likes": 0,
                "comments": 0,
                "shares": 0,
                "status": "Published",
                "title": "Zero View Draft",
            },
            # Deleted post (status=Deleted)
            {
                "post_id": "P-3",
                "platform": "YouTube",
                "content_type": "Live Stream",
                "published_at": "2026-03-15 18:00:00",
                "views": 5000,
                "likes": 300,
                "comments": 40,
                "shares": 20,
                "status": "Deleted",
                "title": "Removed Live",
            },
            # Deleted post by title marker
            {
                "post_id": "P-4",
                "platform": "YouTube",
                "content_type": "Live Stream",
                "published_at": "2026-03-15 18:00:00",
                "views": 2000,
                "likes": 50,
                "comments": 5,
                "shares": 2,
                "status": "Published",
                "title": "[Deleted Post] Old stream",
            },
            # Negative metric row (must be dropped)
            {
                "post_id": "P-5",
                "platform": "X (Twitter)",
                "content_type": "Poll",
                "published_at": "2026-03-10 10:00:00",
                "views": -100,
                "likes": 10,
                "comments": 2,
                "shares": 1,
                "status": "Published",
                "title": "Bad Negative Row",
            },
            # Invalid timestamp row (must be dropped)
            {
                "post_id": "P-6",
                "platform": "LinkedIn",
                "content_type": "Tutorial",
                "published_at": "not-a-date",
                "views": 3000,
                "likes": 90,
                "comments": 10,
                "shares": 5,
                "status": "Published",
                "title": "Bad Timestamp",
            },
            # Extra normal baseline rows so IQR/MAD stats work cleanly
            {
                "post_id": "P-7",
                "platform": "YouTube",
                "content_type": "Tutorial",
                "published_at": "2026-03-11 15:00:00",
                "views": 11000,
                "likes": 400,
                "comments": 60,
                "shares": 40,
                "status": "Published",
                "title": "Tutorial A",
            },
            {
                "post_id": "P-8",
                "platform": "YouTube",
                "content_type": "Tutorial",
                "published_at": "2026-03-12 16:00:00",
                "views": 9500,
                "likes": 350,
                "comments": 55,
                "shares": 25,
                "status": "Published",
                "title": "Tutorial B",
            },
            # Viral outlier post
            {
                "post_id": "P-9",
                "platform": "YouTube",
                "content_type": "Short-Form Video",
                "published_at": "2026-03-14 19:30:00",
                "views": 900000,
                "likes": 110000,
                "comments": 15000,
                "shares": 25000,
                "status": "Published",
                "title": "Mega Viral Shot",
            },
        ]
    )

    cleaned = clean_and_validate_dataframe(raw, "unit_test.csv", config)
    assert cleaned.quality_report.exact_duplicate_rows == 1
    assert cleaned.quality_report.negative_metrics_rows == 1
    assert cleaned.quality_report.invalid_timestamps_rows == 1
    assert cleaned.quality_report.deleted_posts_count == 2
    assert cleaned.quality_report.zero_view_posts == 1

    feat = engineer_features(cleaned.cleaned_df, config)
    scored, _ = apply_engagement_classification(feat, config)

    p1 = scored.loc[scored["post_id"] == "P-1"].iloc[0]
    assert p1["platform"] == "YouTube"
    assert p1["content_type"] == "Short-Form Video"
    assert abs(p1["engagement_rate_pct"] - 6.5) < 1e-4

    p2 = scored.loc[scored["post_id"] == "P-2"].iloc[0]
    assert p2["is_zero_views"] == 1
    assert p2["engagement_rate_pct"] == 0.0
    assert p2["engagement_tier"] == "Zero-View"

    p9 = scored.loc[scored["post_id"] == "P-9"].iloc[0]
    assert p9["is_viral_outlier"] == 1
    assert p9["engagement_tier"] == "Viral"


def test_empty_csv_raises_validation_error():
    config = load_dataset_config()
    with pytest.raises(DataValidationError):
        clean_and_validate_dataframe(pd.DataFrame(), "empty.csv", config)


def test_ten_post_manual_verification_matches_100_percent():
    ver_path = PROJECT_ROOT / "data" / "verification_10_posts.csv"
    ver_df = pd.read_csv(ver_path)
    result = verify_ten_posts(ver_df)
    assert result.total_checked == 10
    assert result.passed_count == 10
    assert result.all_matched is True


def test_api_end_to_end_routes():
    pipeline_state.load_demo_dataset()
    client = TestClient(app)

    r_health = client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.json()["dataset_loaded"] is True

    r_summary = client.get("/api/summary")
    assert r_summary.status_code == 200
    s = r_summary.json()
    assert s["total_active_posts"] > 2000
    assert s["zero_view_posts"] >= 10
    assert s["deleted_posts_excluded"] >= 20
    assert s["viral_outlier_posts"] >= 10
    assert s["best_posting_day"] in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    assert 0 <= s["best_posting_hour"] <= 23
    assert s["top_content_type"] != ""

    r_dq = client.get("/api/data-quality")
    assert r_dq.status_code == 200
    dq = r_dq.json()
    assert dq["rows_before_cleaning"] > dq["rows_after_cleaning"]

    r_ver = client.get("/api/verification-10")
    assert r_ver.status_code == 200
    assert r_ver.json()["all_matched"] is True

    r_posts = client.get("/api/posts?edge_case=zero_views&page_size=10")
    assert r_posts.status_code == 200
    assert r_posts.json()["total"] >= 10
    assert all(p["engagement_rate_pct"] == 0.0 for p in r_posts.json()["items"])

    r_patterns = client.get("/api/engagement-patterns")
    assert r_patterns.status_code == 200
    pat = r_patterns.json()
    assert len(pat["by_day"]) == 7
    assert len(pat["by_hour"]) == 24
    assert len(pat["by_content_type"]) >= 4

    r_sql = client.get("/api/sql-analytics")
    assert r_sql.status_code == 200
    sql_data = r_sql.json()
    assert len(sql_data["content_ranking"]) >= 4
    assert len(sql_data["top_posting_slots"]) >= 5

    r_exp = client.get("/api/export?format=powerbi")
    assert r_exp.status_code == 200
    assert "engagement_rate_pct" in r_exp.text


def test_star_schema_sql_validation_invariants():
    from app.database import query_dicts

    pipeline_state.load_demo_dataset()

    # 1. Zero orphan foreign keys
    orphan_time = query_dicts(
        "SELECT COUNT(*) AS cnt FROM FACT_POSTS fp LEFT JOIN DIM_TIME dt ON fp.time_id = dt.time_id WHERE dt.time_id IS NULL"
    )[0]["cnt"]
    assert orphan_time == 0

    orphan_ct = query_dicts(
        "SELECT COUNT(*) AS cnt FROM FACT_POSTS fp LEFT JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id WHERE dc.content_type_id IS NULL"
    )[0]["cnt"]
    assert orphan_ct == 0

    # 2. Zero-view posts always have ER = 0.0
    zv_mismatch = query_dicts(
        "SELECT COUNT(*) AS cnt FROM FACT_POSTS WHERE is_zero_views = 1 AND engagement_rate_pct <> 0"
    )[0]["cnt"]
    assert zv_mismatch == 0

    # 3. Formula consistency between stored ER and SQL recomputed ER
    formula_diff = query_dicts(
        "SELECT COUNT(*) AS cnt FROM FACT_POSTS WHERE is_deleted = 0 AND views > 0 "
        "AND ABS(engagement_rate_pct - ROUND(100.0 * (likes + comments + shares) / views, 4)) > 0.001"
    )[0]["cnt"]
    assert formula_diff == 0

    # 4. Deleted posts never leak into VW_ACTIVE_POSTS
    deleted_leaks = query_dicts(
        "SELECT COUNT(*) AS cnt FROM VW_ACTIVE_POSTS vp JOIN FACT_POSTS fp ON vp.post_id = fp.post_id WHERE fp.is_deleted = 1"
    )[0]["cnt"]
    assert deleted_leaks == 0

