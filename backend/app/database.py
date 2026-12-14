"""Relational database abstraction: SQLite analytical mirror + Oracle-compatible Star Schema."""

from __future__ import annotations

import logging
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

import pandas as pd

from app.config import Settings, get_settings, resolve_project_path

logger = logging.getLogger(__name__)

SQLITE_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS DIM_TIME (
    time_id INTEGER PRIMARY KEY,
    post_date TEXT NOT NULL,
    post_year INTEGER NOT NULL,
    post_month INTEGER NOT NULL,
    post_day_num INTEGER NOT NULL,
    post_day_name TEXT NOT NULL,
    post_hour INTEGER NOT NULL,
    time_bucket TEXT NOT NULL,
    is_weekend INTEGER NOT NULL,
    is_prime_time INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS DIM_PLATFORM (
    platform_id INTEGER PRIMARY KEY,
    platform_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS DIM_CONTENT_TYPE (
    content_type_id INTEGER PRIMARY KEY,
    content_type_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS DIM_ENGAGEMENT_TIER (
    tier_id INTEGER PRIMARY KEY,
    tier_name TEXT NOT NULL,
    min_er_pct REAL NOT NULL,
    max_er_pct REAL NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS DIM_INGESTION_BATCH (
    batch_id TEXT PRIMARY KEY,
    dataset_name TEXT NOT NULL,
    ingested_at TEXT DEFAULT CURRENT_TIMESTAMP NOT NULL,
    total_raw_rows INTEGER NOT NULL,
    clean_rows INTEGER NOT NULL,
    active_posts INTEGER NOT NULL,
    duplicate_rows INTEGER NOT NULL,
    missing_values_count INTEGER NOT NULL,
    zero_view_posts INTEGER NOT NULL,
    deleted_posts_count INTEGER NOT NULL,
    viral_outlier_posts INTEGER NOT NULL,
    quality_status TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS FACT_POSTS (
    post_id TEXT PRIMARY KEY,
    batch_id TEXT NOT NULL,
    time_id INTEGER NOT NULL,
    platform_id INTEGER NOT NULL,
    content_type_id INTEGER NOT NULL,
    tier_id INTEGER NOT NULL,
    channel_name TEXT NOT NULL,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    published_at_iso TEXT NOT NULL,
    status TEXT NOT NULL,
    duration_seconds INTEGER NOT NULL DEFAULT 0,
    views INTEGER NOT NULL,
    reach INTEGER NOT NULL,
    likes INTEGER NOT NULL,
    comments INTEGER NOT NULL,
    shares INTEGER NOT NULL,
    total_engagements INTEGER NOT NULL,
    engagement_rate_pct REAL NOT NULL,
    er_by_reach_pct REAL NOT NULL,
    weighted_engagement_score REAL NOT NULL,
    is_zero_views INTEGER NOT NULL DEFAULT 0,
    is_deleted INTEGER NOT NULL DEFAULT 0,
    is_viral_outlier INTEGER NOT NULL DEFAULT 0,
    outlier_z_score REAL NOT NULL DEFAULT 0,
    outlier_reason TEXT,
    formula_breakdown TEXT,
    FOREIGN KEY (batch_id) REFERENCES DIM_INGESTION_BATCH(batch_id),
    FOREIGN KEY (time_id) REFERENCES DIM_TIME(time_id),
    FOREIGN KEY (platform_id) REFERENCES DIM_PLATFORM(platform_id),
    FOREIGN KEY (content_type_id) REFERENCES DIM_CONTENT_TYPE(content_type_id),
    FOREIGN KEY (tier_id) REFERENCES DIM_ENGAGEMENT_TIER(tier_id)
);

CREATE INDEX IF NOT EXISTS IDX_FACT_POSTS_TIME ON FACT_POSTS(time_id);
CREATE INDEX IF NOT EXISTS IDX_FACT_POSTS_PLAT ON FACT_POSTS(platform_id);
CREATE INDEX IF NOT EXISTS IDX_FACT_POSTS_CT ON FACT_POSTS(content_type_id);
CREATE INDEX IF NOT EXISTS IDX_FACT_POSTS_FLAGS ON FACT_POSTS(is_deleted, is_zero_views, is_viral_outlier);
CREATE INDEX IF NOT EXISTS IDX_FACT_POSTS_ER ON FACT_POSTS(engagement_rate_pct DESC);
"""

SQLITE_VIEWS_SQL = """
DROP VIEW IF EXISTS VW_ACTIVE_POSTS;
CREATE VIEW VW_ACTIVE_POSTS AS
SELECT
    fp.post_id,
    fp.batch_id,
    dp.platform_name AS platform,
    dc.content_type_name AS content_type,
    det.tier_name AS engagement_tier,
    fp.channel_name,
    fp.category,
    fp.title,
    fp.published_at_iso,
    dt.post_date,
    dt.post_day_num,
    dt.post_day_name,
    dt.post_hour,
    dt.time_bucket,
    dt.is_weekend,
    dt.is_prime_time,
    fp.views,
    fp.reach,
    fp.likes,
    fp.comments,
    fp.shares,
    fp.total_engagements,
    ROUND(COALESCE(100.0 * fp.total_engagements / NULLIF(fp.views, 0), 0.0), 4) AS sql_verified_er_pct,
    fp.engagement_rate_pct,
    fp.er_by_reach_pct,
    fp.weighted_engagement_score,
    fp.is_zero_views,
    fp.is_viral_outlier,
    fp.outlier_z_score,
    fp.outlier_reason,
    fp.formula_breakdown
FROM FACT_POSTS fp
JOIN DIM_TIME dt ON fp.time_id = dt.time_id
JOIN DIM_PLATFORM dp ON fp.platform_id = dp.platform_id
JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
JOIN DIM_ENGAGEMENT_TIER det ON fp.tier_id = det.tier_id
WHERE fp.is_deleted = 0;

DROP VIEW IF EXISTS VW_ENGAGEMENT_SUMMARY;
CREATE VIEW VW_ENGAGEMENT_SUMMARY AS
SELECT
    COUNT(*) AS total_active_posts,
    SUM(views) AS total_views,
    SUM(total_engagements) AS total_engagements,
    ROUND(AVG(CASE WHEN is_zero_views = 0 THEN engagement_rate_pct END), 2) AS avg_engagement_rate_pct,
    ROUND(COALESCE(100.0 * SUM(total_engagements) / NULLIF(SUM(views), 0), 0.0), 2) AS weighted_er_pct,
    SUM(is_zero_views) AS zero_view_posts,
    SUM(is_viral_outlier) AS viral_outlier_posts
FROM FACT_POSTS
WHERE is_deleted = 0;

DROP VIEW IF EXISTS VW_CONTENT_TYPE_RANKING;
CREATE VIEW VW_CONTENT_TYPE_RANKING AS
SELECT
    dc.content_type_name AS content_type,
    COUNT(*) AS total_posts,
    SUM(fp.views) AS total_views,
    ROUND(AVG(fp.views), 1) AS avg_views,
    SUM(fp.total_engagements) AS total_engagements,
    ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct,
    ROUND(AVG(CASE WHEN fp.is_zero_views = 0 AND fp.is_viral_outlier = 0 THEN fp.engagement_rate_pct END), 2) AS non_outlier_avg_er_pct,
    SUM(fp.is_viral_outlier) AS viral_posts,
    RANK() OVER (
        ORDER BY AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END) DESC
    ) AS er_rank
FROM FACT_POSTS fp
JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
WHERE fp.is_deleted = 0
GROUP BY dc.content_type_name;

DROP VIEW IF EXISTS VW_BEST_POSTING_TIME;
CREATE VIEW VW_BEST_POSTING_TIME AS
SELECT
    dt.post_day_num,
    dt.post_day_name,
    dt.post_hour,
    dt.time_bucket,
    COUNT(*) AS total_posts,
    SUM(fp.views) AS total_views,
    SUM(fp.total_engagements) AS total_engagements,
    ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct
FROM FACT_POSTS fp
JOIN DIM_TIME dt ON fp.time_id = dt.time_id
WHERE fp.is_deleted = 0 AND fp.is_zero_views = 0
GROUP BY dt.post_day_num, dt.post_day_name, dt.post_hour, dt.time_bucket;

DROP VIEW IF EXISTS VW_VIRAL_OUTLIER_IMPACT;
CREATE VIEW VW_VIRAL_OUTLIER_IMPACT AS
SELECT
    CASE WHEN is_viral_outlier = 1 THEN 'Viral Outlier Posts' ELSE 'Baseline Normal Posts' END AS cohort,
    COUNT(*) AS post_count,
    SUM(views) AS total_views,
    ROUND(AVG(views), 1) AS avg_views,
    SUM(total_engagements) AS total_engagements,
    ROUND(AVG(CASE WHEN is_zero_views = 0 THEN engagement_rate_pct END), 2) AS avg_er_pct
FROM FACT_POSTS
WHERE is_deleted = 0
GROUP BY is_viral_outlier;

DROP VIEW IF EXISTS VW_EDGE_CASES_AUDIT;
CREATE VIEW VW_EDGE_CASES_AUDIT AS
SELECT
    CASE
        WHEN is_deleted = 1 THEN 'Deleted Posts (Excluded)'
        WHEN is_zero_views = 1 THEN 'Zero-View Posts (Guarded ER=0%)'
        WHEN is_viral_outlier = 1 THEN 'Viral Outlier Posts (Flagged)'
        ELSE 'Normal Active Posts'
    END AS edge_case_category,
    COUNT(*) AS post_count,
    ROUND(AVG(views), 1) AS avg_views,
    ROUND(AVG(engagement_rate_pct), 2) AS avg_er_pct
FROM FACT_POSTS
GROUP BY
    CASE
        WHEN is_deleted = 1 THEN 'Deleted Posts (Excluded)'
        WHEN is_zero_views = 1 THEN 'Zero-View Posts (Guarded ER=0%)'
        WHEN is_viral_outlier = 1 THEN 'Viral Outlier Posts (Flagged)'
        ELSE 'Normal Active Posts'
    END;
"""


def get_sqlite_path(settings: Settings | None = None) -> Path:
    cfg = settings or get_settings()
    path = resolve_project_path(cfg.sqlite_db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def get_db_connection(settings: Settings | None = None) -> Iterator[sqlite3.Connection]:
    db_path = get_sqlite_path(settings)
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_database(settings: Settings | None = None) -> str:
    cfg = settings or get_settings()
    mode_label = "SQLite Analytical Engine (Oracle-Compatible Star Schema)"

    if cfg.db_backend.lower() == "oracle" and cfg.oracle_dsn and cfg.oracle_user:
        try:
            import oracledb  # noqa: F401
            mode_label = f"Oracle DB ({cfg.oracle_dsn}) + Local Analytical Mirror"
        except Exception as exc:
            logger.warning("Oracle driver fallback to SQLite: %s", exc)

    with get_db_connection(cfg) as conn:
        conn.executescript(SQLITE_SCHEMA_SQL)
        conn.executescript(SQLITE_VIEWS_SQL)
        conn.executemany(
            """
            INSERT OR REPLACE INTO DIM_ENGAGEMENT_TIER
                (tier_id, tier_name, min_er_pct, max_er_pct, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "Low", 0.0, 1.99, "Below 2% engagement rate; review hook and thumbnail"),
                (2, "Average", 2.0, 4.99, "Healthy baseline engagement (2% to 4.99%)"),
                (3, "High", 5.0, 9.99, "Strong audience resonance (5% to 9.99%)"),
                (4, "Viral", 10.0, 100.0, "Viral hit (>=10% ER or statistical outlier)"),
                (5, "Zero-View", 0.0, 0.0, "Zero impressions/views; division-by-zero guarded"),
                (6, "Deleted", 0.0, 0.0, "Deleted/removed post excluded from active KPIs"),
            ],
        )
        conn.commit()
    return mode_label


def persist_processed_batch(
    df: pd.DataFrame,
    batch_id: str,
    dataset_name: str,
    quality_stats: dict[str, Any],
    settings: Settings | None = None,
) -> None:
    init_database(settings)
    with get_db_connection(settings) as conn:
        conn.execute("DELETE FROM FACT_POSTS")
        conn.execute("DELETE FROM DIM_TIME")
        conn.execute("DELETE FROM DIM_PLATFORM")
        conn.execute("DELETE FROM DIM_CONTENT_TYPE")
        conn.execute("DELETE FROM DIM_INGESTION_BATCH")

        conn.execute(
            """
            INSERT INTO DIM_INGESTION_BATCH (
                batch_id, dataset_name, total_raw_rows, clean_rows, active_posts,
                duplicate_rows, missing_values_count, zero_view_posts,
                deleted_posts_count, viral_outlier_posts, quality_status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                batch_id,
                dataset_name,
                int(quality_stats["rows_before_cleaning"]),
                int(quality_stats["rows_after_cleaning"]),
                int(quality_stats["active_posts_count"]),
                int(quality_stats["exact_duplicate_rows"]) + int(quality_stats["duplicate_post_ids"]),
                int(quality_stats["missing_values_count"]),
                int(quality_stats["zero_view_posts"]),
                int(quality_stats["deleted_posts_count"]),
                int(quality_stats["viral_outlier_posts"]),
                str(quality_stats["status"]),
            ),
        )

        # Populate DIM_PLATFORM
        platforms = sorted(df["platform"].unique().tolist())
        plat_map = {name: idx + 1 for idx, name in enumerate(platforms)}
        conn.executemany(
            "INSERT INTO DIM_PLATFORM (platform_id, platform_name) VALUES (?, ?)",
            [(pid, pname) for pname, pid in plat_map.items()],
        )

        # Populate DIM_CONTENT_TYPE
        ctypes = sorted(df["content_type"].unique().tolist())
        ct_map = {name: idx + 1 for idx, name in enumerate(ctypes)}
        conn.executemany(
            "INSERT INTO DIM_CONTENT_TYPE (content_type_id, content_type_name) VALUES (?, ?)",
            [(cid, cname) for cname, cid in ct_map.items()],
        )

        # Populate DIM_TIME
        dim_time_df = df[
            [
                "time_id",
                "post_date",
                "post_year",
                "post_month",
                "post_day_num",
                "post_day_name",
                "post_hour",
                "time_bucket",
                "is_weekend",
                "is_prime_time",
            ]
        ].drop_duplicates(subset=["time_id"])

        conn.executemany(
            """
            INSERT INTO DIM_TIME (
                time_id, post_date, post_year, post_month, post_day_num,
                post_day_name, post_hour, time_bucket, is_weekend, is_prime_time
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    int(r[0]), str(r[1]), int(r[2]), int(r[3]), int(r[4]),
                    str(r[5]), int(r[6]), str(r[7]), int(r[8]), int(r[9]),
                )
                for r in dim_time_df.itertuples(index=False, name=None)
            ],
        )

        # Populate FACT_POSTS
        fact_records = []
        for r in df.itertuples(index=False):
            fact_records.append(
                (
                    str(r.post_id),
                    batch_id,
                    int(r.time_id),
                    plat_map[str(r.platform)],
                    ct_map[str(r.content_type)],
                    int(r.tier_id),
                    str(r.channel_name),
                    str(r.category),
                    str(r.title),
                    str(r.published_at_iso),
                    str(r.status),
                    int(r.duration_seconds),
                    int(r.views),
                    int(r.reach),
                    int(r.likes),
                    int(r.comments),
                    int(r.shares),
                    int(r.total_engagements),
                    float(r.engagement_rate_pct),
                    float(r.er_by_reach_pct),
                    float(r.weighted_engagement_score),
                    int(r.is_zero_views),
                    int(r.is_deleted),
                    int(r.is_viral_outlier),
                    float(r.outlier_z_score),
                    str(r.outlier_reason),
                    str(r.formula_breakdown),
                )
            )

        conn.executemany(
            """
            INSERT INTO FACT_POSTS (
                post_id, batch_id, time_id, platform_id, content_type_id, tier_id,
                channel_name, category, title, published_at_iso, status, duration_seconds,
                views, reach, likes, comments, shares, total_engagements,
                engagement_rate_pct, er_by_reach_pct, weighted_engagement_score,
                is_zero_views, is_deleted, is_viral_outlier, outlier_z_score,
                outlier_reason, formula_breakdown
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            fact_records,
        )
        conn.commit()


def query_dicts(sql: str, params: tuple[Any, ...] = (), settings: Settings | None = None) -> list[dict[str, Any]]:
    with get_db_connection(settings) as conn:
        cur = conn.execute(sql, params)
        return [dict(row) for row in cur.fetchall()]
