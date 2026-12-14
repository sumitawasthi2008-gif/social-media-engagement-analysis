# Power BI Dashboard Guide (`powerbi_export.csv`)

## 1. Data Source Connection
1. Open **Power BI Desktop** -> **Get Data** -> **Text/CSV**.
2. Select `powerbi/powerbi_export.csv` (generated automatically by `notebooks/engagement_analysis_pipeline.py` or `GET /api/export?format=powerbi`).
3. Confirm data types in Power Query:
   - `views`, `reach`, `likes`, `comments`, `shares`, `total_engagements`, `post_hour`, `post_day_num`: Whole Number
   - `engagement_rate_pct`, `er_by_reach_pct`, `weighted_engagement_score`, `outlier_z_score`: Decimal Number
   - `post_date`: Date
4. Create a **Disconnected Filter** or page-level filter `post_status_flag = "Active"` on executive pages so deleted posts remain audited without distorting active KPIs.

## 2. DAX Measures
Copy the measures from [`dax_measures.dax`](dax_measures.dax) into Power BI (`Modeling -> New Measure`).

## 3. Recommended 4-Page Report Layout
- **Page 1: Executive Engagement Overview**
  - **KPI Cards (6)**: `Active Posts`, `Total Views`, `Avg Engagement Rate (%)`, `Median Engagement Rate (%)`, `Viral Outlier Posts`, `Zero View Posts`
  - **Slicers (4)**: `platform`, `content_type`, `outlier_flag_label` (Include/Exclude Viral Outliers), `post_date`
  - **Charts**: Clustered Bar Chart (`content_type` vs `Avg Engagement Rate (%)`), Line Chart (`post_hour` vs `Avg Engagement Rate (%)`), Donut Chart (`engagement_tier` count)
- **Page 2: Best Posting Day & Hour Heatmap**
  - **Matrix Visual**: Rows = `post_day_name` (sorted by `post_day_num`), Columns = `post_hour`, Values = `Avg Engagement Rate (%)` with conditional background color formatting (light slate -> emerald).
  - **Bar Chart**: `post_day_name` vs `Avg Engagement Rate (%)`
- **Page 3: Content Type Ranking & Drill-Down**
  - **Table Visual**: `content_type`, `Content Type ER Rank`, `Active Posts`, `Total Views`, `Avg Engagement Rate (%)`, `Avg ER Without Outliers (%)`, `Viral Outlier Posts`.
  - **Drill-Through**: Enable drill-through on `content_type` and `platform` to inspect individual post titles and `formula_breakdown`.
- **Page 4: Edge Cases & Data Quality Audit**
  - **Cards & Tables**: Shows `Deleted Posts Excluded`, `Zero View Posts` (`engagement_rate_pct = 0`), and `Viral Outlier Posts` (`outlier_z_score >= 3.5`).
