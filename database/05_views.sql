-- ============================================================================
-- 05_views.sql
-- Oracle Analytical Views Consumed by Power BI / BI Reporting & Validation
-- ============================================================================

CREATE OR REPLACE VIEW VW_ACTIVE_POSTS AS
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
    fp.outlier_z_score
FROM FACT_POSTS fp
JOIN DIM_TIME dt             ON fp.time_id = dt.time_id
JOIN DIM_PLATFORM dp         ON fp.platform_id = dp.platform_id
JOIN DIM_CONTENT_TYPE dc     ON fp.content_type_id = dc.content_type_id
JOIN DIM_ENGAGEMENT_TIER det ON fp.tier_id = det.tier_id
WHERE fp.is_deleted = 0;

CREATE OR REPLACE VIEW VW_ENGAGEMENT_SUMMARY AS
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

CREATE OR REPLACE VIEW VW_CONTENT_TYPE_RANKING AS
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

CREATE OR REPLACE VIEW VW_BEST_POSTING_TIME AS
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

CREATE OR REPLACE VIEW VW_VIRAL_OUTLIER_IMPACT AS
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

CREATE OR REPLACE VIEW VW_EDGE_CASES_AUDIT AS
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
