-- ============================================================================
-- 03_insert_sample_data.sql
-- Oracle Seed & Sample Loading Script (includes 10 verification & edge posts)
-- ============================================================================

-- 1. Populate Engagement Tiers
INSERT INTO DIM_ENGAGEMENT_TIER VALUES (1, 'Low',       0.00,   1.99, 'Below 2% engagement rate; review hook and thumbnail');
INSERT INTO DIM_ENGAGEMENT_TIER VALUES (2, 'Average',   2.00,   4.99, 'Healthy baseline engagement (2% to 4.99%)');
INSERT INTO DIM_ENGAGEMENT_TIER VALUES (3, 'High',      5.00,   9.99, 'Strong audience resonance (5% to 9.99%)');
INSERT INTO DIM_ENGAGEMENT_TIER VALUES (4, 'Viral',    10.00, 100.00, 'Viral hit (>=10% ER or statistical outlier)');
INSERT INTO DIM_ENGAGEMENT_TIER VALUES (5, 'Zero-View', 0.00,   0.00, 'Zero views; guarded against ORA-01476 division by zero');
INSERT INTO DIM_ENGAGEMENT_TIER VALUES (6, 'Deleted',   0.00,   0.00, 'Deleted/removed post excluded from active KPIs');

-- 2. Populate Platforms & Content Types
INSERT INTO DIM_PLATFORM VALUES (1, 'YouTube');
INSERT INTO DIM_PLATFORM VALUES (2, 'Instagram');
INSERT INTO DIM_PLATFORM VALUES (3, 'X (Twitter)');
INSERT INTO DIM_PLATFORM VALUES (4, 'LinkedIn');

INSERT INTO DIM_CONTENT_TYPE VALUES (1, 'Short-Form Video');
INSERT INTO DIM_CONTENT_TYPE VALUES (2, 'Tutorial / How-To');
INSERT INTO DIM_CONTENT_TYPE VALUES (3, 'Live Stream');
INSERT INTO DIM_CONTENT_TYPE VALUES (4, 'Podcast / Interview');
INSERT INTO DIM_CONTENT_TYPE VALUES (5, 'Carousel / Infographic');
INSERT INTO DIM_CONTENT_TYPE VALUES (6, 'Community Poll / Text');

-- 3. Populate Sample Ingestion Batch
INSERT INTO DIM_INGESTION_BATCH (
    batch_id, dataset_name, total_raw_rows, clean_rows, active_posts,
    duplicate_rows, missing_values_count, zero_view_posts,
    deleted_posts_count, viral_outlier_posts, quality_status
) VALUES (
    'sample-batch-001', 'social_media_posts_sample.csv', 12, 12, 11,
    0, 0, 1, 1, 1, 'WARNING'
);

-- 4. Populate Sample Time Dimension Rows
INSERT INTO DIM_TIME VALUES (2026030912, '2026-03-09', 2026, 3, 0, 'Monday',    12, 'Afternoon (12-17)', 0, 0);
INSERT INTO DIM_TIME VALUES (2026031010, '2026-03-10', 2026, 3, 1, 'Tuesday',   10, 'Morning (06-11)',   0, 0);
INSERT INTO DIM_TIME VALUES (2026031118, '2026-03-11', 2026, 3, 2, 'Wednesday', 18, 'Evening (18-23)',   0, 1);
INSERT INTO DIM_TIME VALUES (2026031217, '2026-03-12', 2026, 3, 3, 'Thursday',  17, 'Afternoon (12-17)', 0, 0);
INSERT INTO DIM_TIME VALUES (2026031320, '2026-03-13', 2026, 3, 4, 'Friday',    20, 'Evening (18-23)',   0, 1);
INSERT INTO DIM_TIME VALUES (2026031419, '2026-03-14', 2026, 3, 5, 'Saturday',  19, 'Evening (18-23)',   1, 1);
INSERT INTO DIM_TIME VALUES (2026031420, '2026-03-14', 2026, 3, 5, 'Saturday',  20, 'Evening (18-23)',   1, 1);
INSERT INTO DIM_TIME VALUES (2026031520, '2026-03-15', 2026, 3, 6, 'Sunday',    20, 'Evening (18-23)',   1, 1);

-- 5. Populate 10 Verification Posts + 1 Deleted Edge Case
INSERT INTO FACT_POSTS VALUES (
    'VER-001', 'sample-batch-001', 2026031419, 1, 1, 3,
    'SportsPulse India', 'Cricket & Sports Highlights', 'Last-Over Thriller Breakdown',
    '2026-03-14T19:30:00', 'Published', 45, 25000, 30000, 1600, 240, 160, 2000, 8.0000, 6.6667, 2560.00,
    0, 0, 0, 1.250, 'Within normal distribution bounds.', '(1,600 + 240 + 160) / 25,000 * 100 = 8.0000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-002', 'sample-batch-001', 2026031320, 1, 2, 3,
    'CreatorLab Media', 'Gaming & Esports', 'Editing Fast-Paced Montages',
    '2026-03-13T20:00:00', 'Published', 720, 18000, 21000, 820, 145, 115, 1080, 6.0000, 5.1429, 1455.00,
    0, 0, 0, 0.850, 'Within normal distribution bounds.', '(820 + 145 + 115) / 18,000 * 100 = 6.0000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-003', 'sample-batch-001', 2026031419, 2, 1, 3,
    'Beats & Backstage', 'Music & Live Concerts', 'Concert Soundcheck Reel',
    '2026-03-14T19:15:00', 'Published', 38, 42000, 51000, 2950, 410, 420, 3780, 9.0000, 7.4118, 5030.00,
    0, 0, 0, 1.750, 'Within normal distribution bounds.', '(2,950 + 410 + 420) / 42,000 * 100 = 9.0000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-004', 'sample-batch-001', 2026031118, 2, 5, 3,
    'Arena Highlights HQ', 'Cricket & Sports Highlights', 'Tournament Stats Carousel',
    '2026-03-11T18:00:00', 'Published', 0, 12500, 15000, 480, 65, 80, 625, 5.0000, 4.1667, 850.00,
    0, 0, 0, 0.420, 'Within normal distribution bounds.', '(480 + 65 + 80) / 12,500 * 100 = 5.0000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-005', 'sample-batch-001', 2026030912, 3, 6, 2,
    'MatchDay Breakdown', 'Cricket & Sports Highlights', 'Player of the Match Poll',
    '2026-03-09T12:30:00', 'Published', 0, 8400, 10200, 175, 42, 35, 252, 3.0000, 2.4706, 364.00,
    0, 0, 0, 0.120, 'Within normal distribution bounds.', '(175 + 42 + 35) / 8,400 * 100 = 3.0000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-006', 'sample-batch-001', 2026031010, 4, 2, 2,
    'CreatorLab Media', 'Tech & Creator Gear', 'Studio Mic Comparison Guide',
    '2026-03-10T10:00:00', 'Published', 540, 9600, 11400, 310, 58, 64, 432, 4.5000, 3.7895, 618.00,
    0, 0, 0, 0.300, 'Within normal distribution bounds.', '(310 + 58 + 64) / 9,600 * 100 = 4.5000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-007', 'sample-batch-001', 2026031520, 1, 3, 3,
    'ProEsports Network', 'Gaming & Esports', 'Finals Pre-Show Live Watchalong',
    '2026-03-15T20:30:00', 'Published', 3600, 65000, 78000, 3100, 680, 250, 4030, 6.2000, 5.1667, 5210.00,
    0, 0, 0, 1.150, 'Within normal distribution bounds.', '(3,100 + 680 + 250) / 65,000 * 100 = 6.2000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-008', 'sample-batch-001', 2026031217, 1, 4, 2,
    'CinemaScope Daily', 'Cinema & Web Series', 'Filmmaker Roundtable Podcast',
    '2026-03-12T17:00:00', 'Published', 2800, 15000, 18500, 420, 95, 55, 570, 3.8000, 3.0811, 775.00,
    0, 0, 0, 0.250, 'Within normal distribution bounds.', '(420 + 95 + 55) / 15,000 * 100 = 3.8000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-009', 'sample-batch-001', 2026031420, 2, 1, 5,
    'FitTrack Studio', 'Fitness & Athletics', 'Zero-View Draft Test Post',
    '2026-03-14T20:00:00', 'Published', 30, 0, 0, 0, 0, 0, 0, 0.0000, 0.0000, 0.00,
    1, 0, 0, 0.000, 'Zero views (views=0); guarded ER=0.00%.', 'Views = 0 -> guarded ER = 0.0000%'
);
INSERT INTO FACT_POSTS VALUES (
    'VER-010', 'sample-batch-001', 2026031419, 1, 1, 4,
    'SportsPulse India', 'Cricket & Sports Highlights', 'VIRAL Mega-Hit Moment',
    '2026-03-14T19:45:00', 'Published', 48, 850000, 1062500, 92000, 18500, 25500, 136000, 16.0000, 12.8000, 205500.00,
    0, 0, 1, 9.450, 'Statistical viral outlier: 850,000 views and 16.00% ER.', '(92,000 + 18,500 + 25,500) / 850,000 * 100 = 16.0000%'
);
INSERT INTO FACT_POSTS VALUES (
    'DEL-001', 'sample-batch-001', 2026031420, 1, 3, 6,
    'Arena Highlights HQ', 'Cricket & Sports Highlights', '[Deleted Post] Removed Stream',
    '2026-03-14T20:10:00', 'Deleted', 600, 3200, 3900, 90, 12, 4, 106, 3.3125, 2.7179, 126.00,
    0, 1, 0, 0.100, 'Post marked Deleted/Removed; excluded from active KPIs.', '(90 + 12 + 4) / 3,200 * 100 = 3.3125%'
);

COMMIT;
