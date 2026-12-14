"""End-to-end engagement analytics pipeline orchestrator and state cache."""

from __future__ import annotations

import logging
import threading
from typing import Any

import pandas as pd

from app.config import Settings, get_settings, load_dataset_config, resolve_project_path
from app.database import init_database, persist_processed_batch
from app.schemas.engagement import (
    DataQualityReport,
    ExecutiveSummaryResponse,
    ProcessPipelineRequest,
    Verification10Response,
)
from app.services.data_cleaning import DataValidationError, clean_and_validate_dataframe
from app.services.engagement_rules import apply_engagement_classification, verify_ten_posts
from app.services.evaluation import build_executive_summary
from app.services.feature_engineering import engineer_features

logger = logging.getLogger(__name__)


class PipelineState:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.raw_df: pd.DataFrame | None = None
        self.dataset_name: str = ""
        self.processed_df: pd.DataFrame | None = None
        self.quality_report: DataQualityReport | None = None
        self.summary: ExecutiveSummaryResponse | None = None
        self.active_metadata: dict[str, Any] = {}
        self.db_mode: str = "SQLite Analytical Engine (Oracle-Compatible Star Schema)"

    def run_pipeline(
        self,
        raw_df: pd.DataFrame,
        dataset_name: str,
        params: ProcessPipelineRequest | None = None,
        settings: Settings | None = None,
        persist_exports: bool = True,
    ) -> tuple[ExecutiveSummaryResponse, DataQualityReport]:
        cfg = settings or get_settings()
        dataset_cfg = load_dataset_config()
        req = params or ProcessPipelineRequest()

        with self._lock:
            cleaning_out = clean_and_validate_dataframe(
                raw_df=raw_df,
                dataset_name=dataset_name,
                config=dataset_cfg,
            )
            feat_df = engineer_features(cleaning_out.cleaned_df, config=dataset_cfg)
            scored_df, active_meta = apply_engagement_classification(
                feat_df,
                config=dataset_cfg,
                iqr_multiplier=req.iqr_multiplier,
                robust_z_threshold=req.robust_z_threshold,
                viral_er_min_pct=req.viral_er_min_pct,
            )

            viral_cnt = int(((scored_df["is_viral_outlier"] == 1) & (scored_df["is_deleted"] == 0)).sum())
            quality_report = cleaning_out.quality_report.model_copy(
                update={"viral_outlier_posts": viral_cnt}
            )
            # Update DataQualityCheckItem for Viral Outliers if not already present
            checks = list(quality_report.checks)
            from app.schemas.engagement import DataQualityCheckItem
            checks.append(
                DataQualityCheckItem(
                    check="Viral Outlier Posts",
                    result=viral_cnt,
                    detail="Detected via IQR fence + Robust MAD Z-score",
                )
            )
            quality_report = quality_report.model_copy(update={"checks": checks})

            db_mode = init_database(cfg)
            persist_processed_batch(
                df=scored_df,
                batch_id=quality_report.batch_id,
                dataset_name=dataset_name,
                quality_stats=quality_report.model_dump(),
                settings=cfg,
            )

            if persist_exports:
                _write_exports(scored_df, cfg)

            active_meta["include_viral_outliers"] = req.include_viral_outliers
            summary = build_executive_summary(
                scored_df=scored_df,
                quality=quality_report,
                dataset_name=dataset_name,
                db_mode=db_mode,
                active_params=active_meta,
                include_viral_outliers=req.include_viral_outliers,
            )

            self.raw_df = raw_df.copy()
            self.dataset_name = dataset_name
            self.processed_df = scored_df
            self.quality_report = quality_report
            self.summary = summary
            self.active_metadata = active_meta
            self.db_mode = db_mode

            return summary, quality_report

    def load_demo_dataset(
        self,
        params: ProcessPipelineRequest | None = None,
        settings: Settings | None = None,
    ) -> tuple[ExecutiveSummaryResponse, DataQualityReport]:
        cfg = settings or get_settings()
        demo_path = resolve_project_path(cfg.demo_dataset_path)
        if not demo_path.exists():
            raise DataValidationError(f"Demo dataset not found at {demo_path}. Run data/prepare_dataset.py first.")
        raw_df = pd.read_csv(demo_path)
        return self.run_pipeline(
            raw_df=raw_df,
            dataset_name=demo_path.name,
            params=params,
            settings=cfg,
            persist_exports=True,
        )

    def ensure_initialized(self, settings: Settings | None = None) -> None:
        if self.processed_df is None or self.summary is None or self.quality_report is None:
            self.load_demo_dataset(settings=settings)

    def get_ten_post_verification(self, settings: Settings | None = None) -> Verification10Response:
        cfg = settings or get_settings()
        ver_path = resolve_project_path(cfg.verification_10_path)
        if not ver_path.exists():
            raise DataValidationError(f"10-post verification file not found at {ver_path}.")
        ver_df = pd.read_csv(ver_path)
        return verify_ten_posts(ver_df)


def _write_exports(scored_df: pd.DataFrame, settings: Settings) -> None:
    cleaned_path = resolve_project_path(settings.cleaned_dataset_path)
    cleaned_path.parent.mkdir(parents=True, exist_ok=True)

    powerbi_path = resolve_project_path(settings.powerbi_export_path)
    powerbi_path.parent.mkdir(parents=True, exist_ok=True)

    export_cols = [
        "post_id",
        "platform",
        "channel_name",
        "content_type",
        "category",
        "title",
        "published_at_iso",
        "post_date",
        "post_year",
        "post_month",
        "post_day_num",
        "post_day_name",
        "post_hour",
        "time_bucket",
        "is_weekend",
        "is_prime_time",
        "status",
        "duration_seconds",
        "views",
        "reach",
        "likes",
        "comments",
        "shares",
        "total_engagements",
        "engagement_rate_pct",
        "er_by_reach_pct",
        "weighted_engagement_score",
        "engagement_tier",
        "is_zero_views",
        "is_deleted",
        "is_viral_outlier",
        "outlier_z_score",
        "outlier_reason",
        "formula_breakdown",
    ]
    avail = [c for c in export_cols if c in scored_df.columns]
    scored_df[avail].to_csv(cleaned_path, index=False)

    # Power BI export excludes deleted rows by default or labels status clearly
    pbi_df = scored_df[avail].copy()
    pbi_df["post_status_flag"] = pbi_df["is_deleted"].map({0: "Active", 1: "Deleted"})
    pbi_df["outlier_flag_label"] = pbi_df["is_viral_outlier"].map({0: "Baseline", 1: "Viral Outlier"})
    pbi_df["zero_views_label"] = pbi_df["is_zero_views"].map({0: "Has Views", 1: "Zero Views"})
    pbi_df.to_csv(powerbi_path, index=False)


pipeline_state = PipelineState()
