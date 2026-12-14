# Star Schema ER Diagram — Social Media Engagement Analysis (Project 24)

`FACT_POSTS` connects to five dimension tables (`DIM_TIME`, `DIM_PLATFORM`, `DIM_CONTENT_TYPE`, `DIM_ENGAGEMENT_TIER`, and `DIM_INGESTION_BATCH`) in an Oracle 19c/21c/23c & SQLite compatible star schema.

```mermaid
erDiagram
    DIM_TIME ||--o{ FACT_POSTS : "time_id (1:N)"
    DIM_PLATFORM ||--o{ FACT_POSTS : "platform_id (1:N)"
    DIM_CONTENT_TYPE ||--o{ FACT_POSTS : "content_type_id (1:N)"
    DIM_ENGAGEMENT_TIER ||--o{ FACT_POSTS : "tier_id (1:N)"
    DIM_INGESTION_BATCH ||--o{ FACT_POSTS : "batch_id (1:N)"

    DIM_TIME {
        NUMBER time_id PK
        VARCHAR2 post_date
        NUMBER post_year
        NUMBER post_month
        NUMBER post_day_num
        VARCHAR2 post_day_name
        NUMBER post_hour
        VARCHAR2 time_bucket
        NUMBER is_weekend
        NUMBER is_prime_time
    }

    DIM_PLATFORM {
        NUMBER platform_id PK
        VARCHAR2 platform_name
    }

    DIM_CONTENT_TYPE {
        NUMBER content_type_id PK
        VARCHAR2 content_type_name
    }

    DIM_ENGAGEMENT_TIER {
        NUMBER tier_id PK
        VARCHAR2 tier_name
        NUMBER min_er_pct
        NUMBER max_er_pct
        VARCHAR2 description
    }

    DIM_INGESTION_BATCH {
        VARCHAR2 batch_id PK
        VARCHAR2 dataset_name
        TIMESTAMP ingested_at
        NUMBER total_raw_rows
        NUMBER clean_rows
        NUMBER active_posts
        NUMBER duplicate_rows
        NUMBER missing_values_count
        NUMBER zero_view_posts
        NUMBER deleted_posts_count
        NUMBER viral_outlier_posts
        VARCHAR2 quality_status
    }

    FACT_POSTS {
        VARCHAR2 post_id PK
        VARCHAR2 batch_id FK
        NUMBER time_id FK
        NUMBER platform_id FK
        NUMBER content_type_id FK
        NUMBER tier_id FK
        VARCHAR2 channel_name
        VARCHAR2 category
        VARCHAR2 title
        VARCHAR2 published_at_iso
        VARCHAR2 status
        NUMBER duration_seconds
        NUMBER views
        NUMBER reach
        NUMBER likes
        NUMBER comments
        NUMBER shares
        NUMBER total_engagements
        NUMBER engagement_rate_pct
        NUMBER er_by_reach_pct
        NUMBER weighted_engagement_score
        NUMBER is_zero_views
        NUMBER is_deleted
        NUMBER is_viral_outlier
        NUMBER outlier_z_score
    }
```
