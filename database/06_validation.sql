-- ============================================================================
-- 06_validation.sql
-- Post-Load Data Integrity, Referential, Formula & Edge-Case Verification
-- ============================================================================

-- 1. Verify Row Counts Across Star Schema Tables
SELECT 'DIM_ENGAGEMENT_TIER' AS table_name, COUNT(*) AS row_count FROM DIM_ENGAGEMENT_TIER UNION ALL
SELECT 'DIM_PLATFORM',        COUNT(*) FROM DIM_PLATFORM        UNION ALL
SELECT 'DIM_CONTENT_TYPE',    COUNT(*) FROM DIM_CONTENT_TYPE    UNION ALL
SELECT 'DIM_INGESTION_BATCH', COUNT(*) FROM DIM_INGESTION_BATCH UNION ALL
SELECT 'DIM_TIME',            COUNT(*) FROM DIM_TIME            UNION ALL
SELECT 'FACT_POSTS',          COUNT(*) FROM FACT_POSTS;

-- 2. Verify Zero Orphaned Dimension Keys (Expected: 0)
SELECT COUNT(*) AS orphan_time_keys
FROM FACT_POSTS fp
LEFT JOIN DIM_TIME dt ON fp.time_id = dt.time_id
WHERE dt.time_id IS NULL;

SELECT COUNT(*) AS orphan_content_keys
FROM FACT_POSTS fp
LEFT JOIN DIM_CONTENT_TYPE dc ON fp.content_type_id = dc.content_type_id
WHERE dc.content_type_id IS NULL;

-- 3. Verify Zero-Views Posts Have engagement_rate_pct = 0.0000 (Expected: 0 mismatches)
SELECT COUNT(*) AS zero_view_formula_mismatches
FROM FACT_POSTS
WHERE is_zero_views = 1 AND engagement_rate_pct <> 0;

-- 4. Verify Formula Consistency Between Stored ER and SQL Recomputed ER (Expected: 0 mismatches)
SELECT COUNT(*) AS formula_discrepancies
FROM FACT_POSTS
WHERE is_deleted = 0
  AND views > 0
  AND ABS(engagement_rate_pct - ROUND(100.0 * (likes + comments + shares) / views, 4)) > 0.001;

-- 5. Verify Deleted Posts Are Excluded From VW_ACTIVE_POSTS (Expected: 0)
SELECT COUNT(*) AS deleted_leaks_in_active_view
FROM VW_ACTIVE_POSTS vp
JOIN FACT_POSTS fp ON vp.post_id = fp.post_id
WHERE fp.is_deleted = 1;

-- 6. Smoke-Test All Analytical Views
SELECT * FROM VW_ENGAGEMENT_SUMMARY;
SELECT * FROM VW_CONTENT_TYPE_RANKING ORDER BY er_rank;
SELECT * FROM VW_VIRAL_OUTLIER_IMPACT;
SELECT * FROM VW_EDGE_CASES_AUDIT;
