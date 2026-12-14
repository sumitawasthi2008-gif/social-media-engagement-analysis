"""Standalone Reproducible Social Media Engagement Analysis Pipeline Script.

Run from project root:
    python notebooks/engagement_analysis_pipeline.py
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.analytics import get_sql_analytics_bundle  # noqa: E402
from app.services.pipeline import pipeline_state  # noqa: E402


def main() -> None:
    print("=" * 76)
    print("SOCIAL MEDIA ENGAGEMENT ANALYSIS PIPELINE (PROJECT 24)")
    print("=" * 76)

    summary, quality = pipeline_state.load_demo_dataset()
    sql_bundle = get_sql_analytics_bundle()
    ver10 = pipeline_state.get_ten_post_verification()

    print(f"\n[1] DATASET OVERVIEW: {summary.dataset_name}")
    print(f"    Raw Rows              : {quality.rows_before_cleaning:,}")
    print(f"    Clean Rows            : {quality.rows_after_cleaning:,}")
    print(f"    Active Posts (KPIs)   : {summary.total_active_posts:,}")
    print(f"    Quality Status        : {quality.status}")
    print(f"    Deleted Excluded      : {summary.deleted_posts_excluded:,}")
    print(f"    Zero-View Guarded     : {summary.zero_view_posts:,}")
    print(f"    Viral Outliers        : {summary.viral_outlier_posts:,}")

    print("\n[2] ENGAGEMENT KPIS & FORMULA VERIFICATION")
    print("    Formula               : ER (%) = ((Likes + Comments + Shares) / Views) * 100")
    print(f"    Total Views           : {summary.total_views:,}")
    print(f"    Total Engagements     : {summary.total_engagements:,}")
    print(f"    Avg ER (With Outliers): {summary.outlier_impact.with_outliers_mean_er_pct:.2f}%")
    print(f"    Avg ER (No Outliers)  : {summary.outlier_impact.without_outliers_mean_er_pct:.2f}%")
    print(f"    Median ER             : {summary.median_engagement_rate_pct:.2f}%")
    print(f"    10-Post Manual Audit  : {ver10.passed_count}/{ver10.total_checked} matched (all_matched={ver10.all_matched})")

    print("\n[3] BEST POSTING TIME & CONTENT TYPE RANKING (SQL STAR SCHEMA)")
    print(f"    Best Posting Day      : {summary.best_posting_day} ({summary.best_posting_day_er_pct:.2f}% avg ER)")
    print(f"    Best Posting Hour     : {summary.best_posting_hour_label} ({summary.best_posting_hour_er_pct:.2f}% avg ER)")
    print(f"    Optimal Day+Hour Slot : {summary.best_day_hour_slot}")
    print("    Content Types Ranked:")
    for row in sql_bundle["content_ranking"]:
        print(
            f"      #{row['er_rank']} {row['content_type']:<24} | Posts: {row['total_posts']:>4} "
            f"| Avg ER: {row['avg_er_pct']:.2f}% | Viral: {row['viral_posts']}"
        )

    print("\n[4] AUTOMATED INSIGHTS SUMMARY")
    for field, val in summary.insights.model_dump().items():
        print(f"    * {field}: {val}")

    print("\n[5] EXPORTS GENERATED")
    print("    - data/processed/cleaned_posts.csv")
    print("    - data/processed/social_engagement.db")
    print("    - powerbi/powerbi_export.csv")


if __name__ == "__main__":
    main()
