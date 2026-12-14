-- ============================================================================
-- 01_create_tables.sql
-- Oracle Database DDL: Star Schema for Social Media Engagement Analysis (Proj 24)
-- Compatible with Oracle 19c / 21c / 23c XE
-- ============================================================================

-- Cleanly drop existing objects if re-running
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_EDGE_CASES_AUDIT'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_VIRAL_OUTLIER_IMPACT'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_BEST_POSTING_TIME'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_CONTENT_TYPE_RANKING'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_ENGAGEMENT_SUMMARY'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP VIEW VW_ACTIVE_POSTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE FACT_POSTS CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_TIME CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_PLATFORM CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_CONTENT_TYPE CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_ENGAGEMENT_TIER CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE DIM_INGESTION_BATCH CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/

-- Dimension 1: DIM_TIME (Date, Day-of-Week, Hour, Time Bucket)
CREATE TABLE DIM_TIME (
    time_id         NUMBER(12)    NOT NULL,
    post_date       VARCHAR2(10)  NOT NULL,
    post_year       NUMBER(4)     NOT NULL,
    post_month      NUMBER(2)     NOT NULL,
    post_day_num    NUMBER(1)     NOT NULL,
    post_day_name   VARCHAR2(15)  NOT NULL,
    post_hour       NUMBER(2)     NOT NULL,
    time_bucket     VARCHAR2(30)  NOT NULL,
    is_weekend      NUMBER(1)     NOT NULL,
    is_prime_time   NUMBER(1)     NOT NULL
);

-- Dimension 2: DIM_PLATFORM
CREATE TABLE DIM_PLATFORM (
    platform_id     NUMBER(4)     NOT NULL,
    platform_name   VARCHAR2(40)  NOT NULL
);

-- Dimension 3: DIM_CONTENT_TYPE
CREATE TABLE DIM_CONTENT_TYPE (
    content_type_id   NUMBER(4)     NOT NULL,
    content_type_name VARCHAR2(60)  NOT NULL
);

-- Dimension 4: DIM_ENGAGEMENT_TIER
CREATE TABLE DIM_ENGAGEMENT_TIER (
    tier_id         NUMBER(4)     NOT NULL,
    tier_name       VARCHAR2(20)  NOT NULL,
    min_er_pct      NUMBER(6,2)   NOT NULL,
    max_er_pct      NUMBER(6,2)   NOT NULL,
    description     VARCHAR2(200) NOT NULL
);

-- Dimension 5: DIM_INGESTION_BATCH (Data-Quality Audit Trail)
CREATE TABLE DIM_INGESTION_BATCH (
    batch_id             VARCHAR2(64)  NOT NULL,
    dataset_name         VARCHAR2(150) NOT NULL,
    ingested_at          TIMESTAMP     DEFAULT CURRENT_TIMESTAMP NOT NULL,
    total_raw_rows       NUMBER(12)    NOT NULL,
    clean_rows           NUMBER(12)    NOT NULL,
    active_posts         NUMBER(12)    NOT NULL,
    duplicate_rows       NUMBER(12)    NOT NULL,
    missing_values_count NUMBER(12)    NOT NULL,
    zero_view_posts      NUMBER(12)    NOT NULL,
    deleted_posts_count  NUMBER(12)    NOT NULL,
    viral_outlier_posts  NUMBER(12)    NOT NULL,
    quality_status       VARCHAR2(20)  NOT NULL
);

-- Fact Table: FACT_POSTS
CREATE TABLE FACT_POSTS (
    post_id                   VARCHAR2(32)   NOT NULL,
    batch_id                  VARCHAR2(64)   NOT NULL,
    time_id                   NUMBER(12)     NOT NULL,
    platform_id               NUMBER(4)      NOT NULL,
    content_type_id           NUMBER(4)      NOT NULL,
    tier_id                   NUMBER(4)      NOT NULL,
    channel_name              VARCHAR2(100)  NOT NULL,
    category                  VARCHAR2(80)   NOT NULL,
    title                     VARCHAR2(250)  NOT NULL,
    published_at_iso          VARCHAR2(32)   NOT NULL,
    status                    VARCHAR2(20)   NOT NULL,
    duration_seconds          NUMBER(10)     DEFAULT 0 NOT NULL,
    views                     NUMBER(14)     NOT NULL,
    reach                     NUMBER(14)     NOT NULL,
    likes                     NUMBER(12)     NOT NULL,
    comments                  NUMBER(12)     NOT NULL,
    shares                    NUMBER(12)     NOT NULL,
    total_engagements         NUMBER(12)     NOT NULL,
    engagement_rate_pct       NUMBER(8,4)    NOT NULL,
    er_by_reach_pct           NUMBER(8,4)    NOT NULL,
    weighted_engagement_score NUMBER(14,2)   NOT NULL,
    is_zero_views             NUMBER(1)      DEFAULT 0 NOT NULL,
    is_deleted                NUMBER(1)      DEFAULT 0 NOT NULL,
    is_viral_outlier          NUMBER(1)      DEFAULT 0 NOT NULL,
    outlier_z_score           NUMBER(8,3)    DEFAULT 0 NOT NULL,
    outlier_reason            VARCHAR2(400),
    formula_breakdown         VARCHAR2(400)
);
