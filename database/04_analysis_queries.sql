-- ============================================================================
-- 04_analysis_queries.sql
-- Oracle SQL Analytical Queries: Engagement Rate, Best Day/Hour, Content Ranking
-- ============================================================================

-- 1. Overall Active Engagement Summary (Excludes Deleted Posts, Guards Zero Views)
SELECT
    COUNT(*)                                                                  AS active_posts,
    SUM(views)                                                                AS total_views,
    SUM(total_engagements)                                                    AS total_engagements,
    ROUND(AVG(CASE WHEN is_zero_views = 0 THEN engagement_rate_pct END), 2)   AS avg_engagement_rate_pct,
    ROUND(MEDIAN(CASE WHEN is_zero_views = 0 THEN engagement_rate_pct END), 2)AS median_engagement_rate_pct,
    ROUND(100.0 * SUM(total_engagements) / NULLIF(SUM(views), 0), 2)          AS weighted_er_pct,
    SUM(is_zero_views)                                                        AS zero_view_posts,
    SUM(is_viral_outlier)                                                     AS viral_outlier_posts
FROM FACT_POSTS
WHERE is_deleted = 0;

-- 2. Verify Documented Engagement Rate Formula Across 10 Sample / Verification Posts
SELECT
    post_id,
    views,
    likes,
    comments,
    shares,
    (likes + comments + shares)                                                AS calc_total_engagements,
    ROUND(COALESCE(100.0 * (likes + comments + shares) / NULLIF(views, 0), 0), 4) AS sql_calc_er_pct,
    engagement_rate_pct                                                        AS stored_er_pct,
    is_zero_views,
    is_viral_outlier
FROM FACT_POSTS
WHERE is_deleted = 0
ORDER BY post_id
FETCH FIRST 10 ROWS ONLY;

-- 3. Best Posting Day of Week (Ranked by Average Engagement Rate)
SELECT
    dt.post_day_num,
    dt.post_day_name,
    COUNT(*)                                                                  AS total_posts,
    SUM(fp.views)                                                             AS total_views,
    ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct,
    RANK() OVER (
        ORDER BY AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END) DESC
    )                                                                         AS day_rank
FROM FACT_POSTS fp
JOIN DIM_TIME dt ON fp.time_id = dt.time_id
WHERE fp.is_deleted = 0
GROUP BY dt.post_day_num, dt.post_day_name
ORDER BY day_rank;

-- 4. Best Posting Hour of Day (00 to 23)
SELECT
    dt.post_hour,
    dt.time_bucket,
    COUNT(*)                                                                  AS total_posts,
    SUM(fp.views)                                                             AS total_views,
    ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_pct,
    DENSE_RANK() OVER (
        ORDER BY AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END) DESC
    )                                                                         AS hour_rank
FROM FACT_POSTS fp
JOIN DIM_TIME dt ON fp.time_id = dt.time_id
WHERE fp.is_deleted = 0 AND fp.is_zero_views = 0
GROUP BY dt.post_hour, dt.time_bucket
ORDER BY hour_rank;

-- 5. Best (Day, Hour) Posting Slot (Minimum 3 Posts per Slot)
SELECT
    dt.post_day_name,
    dt.post_hour,
    COUNT(*)                                                                  AS post_count,
    ROUND(AVG(fp.engagement_rate_pct), 2)                                     AS avg_er_pct,
    SUM(fp.total_engagements)                                                 AS total_engagements
FROM FACT_POSTS fp
JOIN DIM_TIME dt ON fp.time_id = dt.time_id
WHERE fp.is_deleted = 0 AND fp.is_zero_views = 0
GROUP BY dt.post_day_name, dt.post_hour
HAVING COUNT(*) >= 3
ORDER BY avg_er_pct DESC
FETCH FIRST 10 ROWS ONLY;

-- 6. Top Content Types Ranked (With & Without Viral Outliers)
SELECT
    dc.content_type_name                                                      AS content_type,
    COUNT(*)                                                                  AS total_posts,
    SUM(fp.views)                                                             AS total_views,
    ROUND(AVG(fp.views), 1)                                                   AS avg_views,
    ROUND(AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_with_outliers,
    ROUND(AVG(CASE WHEN fp.is_zero_views = 0 AND fp.is_viral_outlier = 0 THEN fp.engagement_rate_pct END), 2) AS avg_er_without_outliers,
    SUM(fp.is_viral_outlier)                                                  AS viral_posts,
    RANK() OVER (
        ORDER BY AVG(CASE WHEN fp.is_zero_views = 0 THEN fp.engagement_rate_pct END) DESC
    )                                                                         AS er_rank
FROM FACT_POSTS fp
JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
WHERE fp.is_deleted = 0
GROUP BY dc.content_type_name
ORDER BY er_rank;

-- 7. Platform Performance & Engagement Tier Breakdown
SELECT
    dp.platform_name                                                          AS platform,
    det.tier_name                                                             AS engagement_tier,
    COUNT(*)                                                                  AS post_count,
    SUM(fp.views)                                                             AS total_views,
    ROUND(AVG(fp.engagement_rate_pct), 2)                                     AS avg_er_pct
FROM FACT_POSTS fp
JOIN DIM_PLATFORM dp        ON fp.platform_id = dp.platform_id
JOIN DIM_ENGAGEMENT_TIER det ON fp.tier_id = det.tier_id
WHERE fp.is_deleted = 0
GROUP BY dp.platform_name, det.tier_id, det.tier_name
ORDER BY dp.platform_name, det.tier_id;

-- 8. Viral Outlier Impact Comparison
SELECT
    CASE WHEN is_viral_outlier = 1 THEN 'Viral Outlier Posts' ELSE 'Baseline Normal Posts' END AS cohort,
    COUNT(*)                                                                  AS post_count,
    SUM(views)                                                                AS total_views,
    ROUND(AVG(views), 1)                                                      AS avg_views,
    ROUND(AVG(CASE WHEN is_zero_views = 0 THEN engagement_rate_pct END), 2)   AS avg_er_pct
FROM FACT_POSTS
WHERE is_deleted = 0
GROUP BY is_viral_outlier;
