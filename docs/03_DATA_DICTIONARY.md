# 3. Dataset Sourcing & Data Dictionary (P4 & P5)

## 3.1 Public Dataset Options (Reference Alternatives)
For reproducibility and automated edge-case testing, this project uses a deterministic fixed-seed dataset (`data/prepare_dataset.py`, `seed=42`). The pipeline and CSV uploader also directly support public datasets such as:
1. **Kaggle — Trending YouTube Video Statistics** (CC0 Public Domain): `https://www.kaggle.com/datasets/datasnaek/youtube-new`
2. **Kaggle — Social Media Engagement Dataset** (CC0 / Open): `https://www.kaggle.com/datasets/subashmaster0411/social-media-engagement-dataset`
3. **Kaggle — Global YouTube Statistics** (CC0 Public Domain): `https://www.kaggle.com/datasets/nelgiriyewithana/global-youtube-statistics-2023`

## 3.2 Raw Input Schema (`data/raw/social_media_posts_raw.csv`)
- **Row Count:** `2,531` raw rows (`2,450` baseline + `15` zero-view + `28` deleted + `18` viral outliers + `14` exact duplicates + `6` duplicate `post_id`s)
- **Injected Data-Quality Test Cases:** Exact duplicates (`14`), duplicate IDs (`6`), missing values (`24`), negative metrics (`10`), invalid timestamps (`6`), inconsistent platform/content casing (`~40`), zero views (`15`), deleted posts (`28`), viral outliers (`18` injected + statistical outliers).

| Column | Type | Nullable | Description & Validation Rule |
|---|---|---|---|
| `post_id` | `VARCHAR2(32)` | No | Unique post identifier (`POST-00001`). Duplicate IDs deduplicated on ingestion. |
| `platform` | `VARCHAR2(40)` | No | Social network (`YouTube`, `Instagram`, `X (Twitter)`, `LinkedIn`). Casing normalized. |
| `channel_name` | `VARCHAR2(100)` | Yes | Creator / channel name. Missing values imputed to `"Unknown Channel"`. |
| `content_type` | `VARCHAR2(60)` | No | Content format (6 standardized categories). Variants like `shorts`, `LIVE` normalized. |
| `category` | `VARCHAR2(80)` | Yes | Sports & Entertainment niche (`Cricket & Sports Highlights`, `Gaming & Esports`, etc.). |
| `title` | `VARCHAR2(250)` | No | Post title or caption. `[Deleted Post]` triggers `is_deleted = 1`. |
| `published_at` | `TIMESTAMP/TEXT` | No | Publish timestamp (`YYYY-MM-DD HH:MM:SS`). Unparseable dates dropped & logged. |
| `views` | `NUMBER(14)` | No | Total views/impressions (`>= 0`). Negative rows dropped; `0` flagged as `is_zero_views = 1`. |
| `reach` | `NUMBER(14)` | Yes | Unique reach. Missing values filled with `views`. |
| `likes` | `NUMBER(12)` | Yes | Like/reaction count (`>= 0`). Missing filled with `0`; negative rows dropped. |
| `comments` | `NUMBER(12)` | Yes | Comment/reply count (`>= 0`). Missing filled with `0`; negative rows dropped. |
| `shares` | `NUMBER(12)` | Yes | Share/repost count (`>= 0`). Missing filled with `0`; negative rows dropped. |
| `status` | `VARCHAR2(20)` | No | `Published` or `Deleted`. Deleted posts flagged (`is_deleted = 1`) and excluded from active KPIs. |
| `duration_seconds` | `NUMBER(10)` | Yes | Media length in seconds (`0` for carousels/polls). Missing filled with `0`. |

## 3.3 Star Schema Warehouse Tables (`FACT_POSTS` & Dimensions)
| Table | Role | Primary Key | Key Columns |
|---|---|---|---|
| `DIM_TIME` | Time dimension | `time_id` | `post_date`, `post_year`, `post_month`, `post_day_num`, `post_day_name`, `post_hour`, `time_bucket`, `is_weekend`, `is_prime_time` |
| `DIM_PLATFORM` | Network dimension | `platform_id` | `platform_name` |
| `DIM_CONTENT_TYPE` | Format dimension | `content_type_id` | `content_type_name` |
| `DIM_ENGAGEMENT_TIER` | Performance band | `tier_id` | `tier_name` (`Low`, `Average`, `High`, `Viral`, `Zero-View`, `Deleted`), `min_er_pct`, `max_er_pct` |
| `DIM_INGESTION_BATCH` | Data-quality audit | `batch_id` | `total_raw_rows`, `clean_rows`, `active_posts`, `duplicate_rows`, `zero_view_posts`, `deleted_posts_count`, `viral_outlier_posts`, `quality_status` |
| `FACT_POSTS` | Central fact table | `post_id` | Foreign keys + `views`, `reach`, `likes`, `comments`, `shares`, `total_engagements`, `engagement_rate_pct`, `er_by_reach_pct`, `weighted_engagement_score`, `is_zero_views`, `is_deleted`, `is_viral_outlier`, `outlier_z_score` |
