# 6. Viva Q&A & Demo Video Walkthrough Guide (P18)

## 6.1 Common Viva Questions & Model Answers

**Q1. What is the engagement rate formula you used, and why did you choose it?**  
**Ans:** We use **Engagement Rate by Views (%)**: `((Likes + Comments + Shares) / Views) * 100`. Views-based engagement rate is the standard benchmark for video-heavy Sports & Entertainment platforms (like YouTube Shorts/Reels/Live Streams) because it measures how effectively reached viewers actively interact with the content. We also compute `ER by Reach (%)` and `Weighted Engagement Score` (`1*Likes + 2*Comments + 3*Shares`) as secondary metrics.

**Q2. How does your system prevent division-by-zero errors for zero-view posts?**  
**Ans:** In Python (`feature_engineering.py`), we use `np.where(views > 0, ..., 0.0)`. In Oracle SQL (`04_analysis_queries.sql` and `05_views.sql`), we wrap the denominator in `NULLIF(views, 0)` combined with `COALESCE(..., 0.0)`, preventing `ORA-01476: divisor is equal to zero`. In Excel, we use `IF(E2=0, 0, ...)`, and in Power BI DAX we use `DIVIDE(..., 0)`. All `15` zero-view posts are tagged `is_zero_views = 1` and `engagement_tier = 'Zero-View'`.

**Q3. How are deleted posts handled?**  
**Ans:** Posts with `status = 'Deleted'` or `[Deleted Post]` in the title (`28` rows) are flagged with `is_deleted = 1` during Python cleaning. They are persisted in `FACT_POSTS` for audit transparency (`VW_EDGE_CASES_AUDIT`) and excluded from all active KPIs (`WHERE is_deleted = 0` in `VW_ACTIVE_POSTS` and Power BI).

**Q4. Why do you detect viral outliers, and why use Median / MAD instead of just Mean / Standard Deviation?**  
**Ans:** Standard mean and standard deviation are heavily pulled upward by a few mega-viral posts (`61` viral posts hold `39.40%` of all views in our dataset). Using **IQR (`Q3 + 3.0 * IQR`)** and **Robust Z-Score via Median Absolute Deviation (`MAD`)** prevents extreme outliers from masking other outliers. We also report Mean ER **with outliers (`5.14%`)**, **without outliers (`5.02%`)**, and **Median ER (`4.60%`)**.

**Q5. Explain your Star Schema design.**  
**Ans:** `FACT_POSTS` is the central fact table storing granular metrics (`views`, `likes`, `comments`, `shares`, `engagement_rate_pct`) and edge-case flags. It joins via foreign keys to 5 dimension tables: `DIM_TIME`, `DIM_PLATFORM`, `DIM_CONTENT_TYPE`, `DIM_ENGAGEMENT_TIER`, and `DIM_INGESTION_BATCH`.

**Q6. What are your key business findings?**  
**Ans:** **Saturday** (`6.70%` avg ER) is the best posting day, **19:00 / 7 PM** (`9.05%` avg ER) is the best posting hour, and **Saturday at 19:00** (`10.89%` avg ER) is the #1 posting slot. **Short-Form Video** ranks #1 in engagement rate (`6.82%`), followed by **Tutorial / How-To** (`5.36%`) and **Live Stream** (`5.24%`).

---

## 6.2 3-Minute Demo Video Script (For HCL / College Submission)
1. **0:00–0:30 (Introduction & Problem):** Show `README.md` / Project 24 overview and explain the problem statement, engagement formula, and 3 key test cases (zero views, deleted posts, viral outliers).
2. **0:30–1:15 (Python Pipeline & SQL Star Schema):** Run `python notebooks/engagement_analysis_pipeline.py` in terminal, highlighting raw-to-clean row counts (`2,531 -> 2,495`), `10/10` verification match, best day/hour, and Oracle SQL scripts in `database/`.
3. **1:15–2:20 (Live 6-Page Dashboard Walkthrough):** Open `http://localhost:5173` and tour:
   - *Executive Overview* (KPI cards & Insights)
   - *Day/Hour & Content* (7×24 Heatmap & Ranked Content Types)
   - *Post Explorer* (filter `Edge Case Filter: Zero-View Posts` and `Viral Outlier Posts`, click `Detail` to show formula breakdown)
   - *10-Post Verification* & *Data Quality* tabs
4. **2:20–3:00 (Excel, Power BI & Tests):** Show `docs/10_post_manual_verification.xlsx`, `powerbi/powerbi_export.csv` + `README_POWERBI.md`, and run `pytest backend/tests/test_pipeline.py -v` showing all tests passing.
