# 4. Data-Quality Report & Insights Summary

## 4.1 Ingestion & Data-Quality Audit (`social_media_posts_raw.csv`)
- **Quality Status:** `WARNING` (anomalies detected, audited, and deterministically cleaned)
- **Date Range Covered:** `2025-07-01` to `2026-06-30`

| Audit Check | Observed Count | Handling Action |
|---|---|---|
| **Total Raw Rows** | `2,531` | Read from `data/raw/social_media_posts_raw.csv` |
| **Exact Duplicate Rows** | `14` | Dropped (keeping first occurrence) |
| **Duplicate `post_id` Collisions** | `6` | Deduplicated by `post_id` |
| **Invalid Timestamps** | `6` | Dropped unparseable `published_at` rows |
| **Negative Metric Rows** | `10` | Dropped rows with negative `views`/`likes`/`comments`/`shares` |
| **Missing Cell Values** | `24` | Imputed numeric interactions to `0`; text to `"Unknown Channel"` |
| **Inconsistent Text Labels** | Normalized | Standardized `youtube`/`YT` -> `YouTube`, `shorts` -> `Short-Form Video`, etc. |
| **Clean Rows Stored in Warehouse** | `2,495` | Persisted to `FACT_POSTS` |
| **Deleted Posts Flagged** | `28` | Retained with `is_deleted = 1`; **excluded** from active KPIs |
| **Active Posts for KPIs** | `2,467` | Published, valid, non-deleted posts |
| **Zero-View Active Posts** | `15` | Retained with `is_zero_views = 1`; guarded `ER = 0.0000%` |
| **Statistical Viral Outliers** | `61` | Flagged via IQR upper fence + Robust MAD Z-Score (`>= 3.5`) |

## 4.2 10-Post Manual Verification Result
- **Documented Formula:** `Engagement Rate (%) = ((Likes + Comments + Shares) / Views) * 100` (with `Views = 0 -> 0.0000%`)
- **Audit Result:** **10 / 10 (`100%`) Exact Match** across Python (`pipeline.py`), SQL (`04_analysis_queries.sql`), FastAPI (`/api/verification-10`), and Excel (`docs/10_post_manual_verification.xlsx`), including edge cases `VER-009` (`0` views -> `0.0000%`) and `VER-010` (`850,000` views -> `16.0000%` viral outlier).

## 4.3 Key Analytical Insights
1. **Volume & Baseline Engagement:** The `2,467` active posts generated **`62,935,172` total views** and **`6,017,978` total engagements**. Overall mean engagement rate is **`5.14%`**, while the median engagement rate is **`4.60%`**.
2. **Best Posting Day & Hour:**
   - **Best Day:** **Saturday** leads all days of the week with **`6.70%` average ER**.
   - **Best Hour:** **19:00 (7:00 PM)** achieves the highest hourly engagement rate at **`9.05%` average ER**.
   - **Optimal Posting Slot:** **Saturday at 19:00 (7:00 PM)** delivers **`10.89%` average ER**.
3. **Top Content Types Ranked (by Average Engagement Rate):**
   - **#1 Short-Form Video:** `705` posts | **`6.82%` avg ER** | `30` viral hits
   - **#2 Tutorial / How-To:** `491` posts | **`5.36%` avg ER** | `1` viral hit
   - **#3 Live Stream:** `348` posts | **`5.24%` avg ER** | `28` viral hits
   - **#4 Carousel / Infographic:** `354` posts | **`4.25%` avg ER** | `0` viral hits
   - **#5 Podcast / Interview:** `339` posts | **`3.75%` avg ER** | `2` viral hits
   - **#6 Community Poll / Text:** `230` posts | **`2.71%` avg ER** | `0` viral hits
4. **Viral Outlier Distortion Analysis:** The `61` viral outlier posts represent only `2.47%` of active posts yet account for **`39.40%` of total views** and lift mean ER from **`5.02%` (without outliers)** to **`5.14%` (with outliers)**. Reporting both mean-without-outliers and median prevents skewed content planning.
5. **Actionable Creator Recommendation:** Focus `Short-Form Video` and `Live Stream` releases on **Friday–Saturday evenings (18:00–21:00, peaking at 19:00)** while pairing `Tutorial / How-To` evergreen videos for steady weekday discovery.
