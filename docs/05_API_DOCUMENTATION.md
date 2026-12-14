# 5. FastAPI REST API Documentation

Base URL (local): `http://localhost:8000` | Interactive Swagger Docs: `http://localhost:8000/docs`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Service health check, active dataset name, and database mode. |
| `GET` | `/api/summary` | Executive KPIs, best posting day/hour, top content type, outlier impact, and insights summary. |
| `GET` | `/api/data-quality` | Full ingestion audit report (duplicates, missing cells, negative rows, zero views, deleted posts). |
| `GET` | `/api/verification-10` | Executes live formula verification on the 10-post reference audit sheet. |
| `GET` | `/api/engagement-patterns` | Filtered analytics by `platform`, `content_type`, and `include_viral_outliers` (day, hour, 7×24 heatmap, content ranking, monthly trend). |
| `GET` | `/api/sql-analytics` | Queries SQLite/Oracle views (`VW_ENGAGEMENT_SUMMARY`, `VW_CONTENT_TYPE_RANKING`, `VW_BEST_POSTING_TIME`, `VW_EDGE_CASES_AUDIT`). |
| `GET` | `/api/posts` | Paginated & filterable post explorer (`platform`, `content_type`, `engagement_tier`, `edge_case=zero_views|deleted|viral_outlier`, `search`). |
| `GET` | `/api/posts/{post_id}` | Detailed per-post formula breakdown (`(likes+comments+shares)/views*100`) and outlier Z-score diagnostics. |
| `POST` | `/api/upload` | Upload a custom `.csv` social media dataset, validate schema, clean, persist to warehouse, and return summary. |
| `POST` | `/api/process` | Reprocess demo or uploaded dataset with custom outlier sensitivity controls (`include_viral_outliers`, `iqr_multiplier`, `robust_z_threshold`). |
| `GET` | `/api/export?format=powerbi|cleaned|verification` | Download Power BI CSV, cleaned dataset CSV, or 10-post verification CSV. |
