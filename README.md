# Social Media Engagement Analysis System (Project 24)

[![Live App](https://img.shields.io/badge/Live%20Website-Open%20Dashboard-059669?style=for-the-badge)](https://social-media-engagement-app-production.up.railway.app)
[![API Docs](https://img.shields.io/badge/API%20Docs-Swagger%20UI-1E3A5F?style=for-the-badge)](https://social-media-engagement-app-production.up.railway.app/docs)

**Live Hosted Dashboard:** https://social-media-engagement-app-production.up.railway.app  
**Domain:** Sports and Entertainment | **Author:** Sumit Awasthi (Roll No. `2500320101195`, CSE-34, ABES Engineering College)  
**GitHub Repository:** https://github.com/sumitawasthi2008-gif/social-media-engagement-analysis  
**Stack:** Python 3.13, Pandas, FastAPI, Oracle 19c/21c/23c SQL, SQLite, React + TypeScript, Power BI, Excel, Pytest, Docker

An industry-grade, end-to-end data analytics engineering project fulfilling every criterion of **Project 24 (Social Media Engagement Analysis)** from the B.Tech II-Year Data Analytics curriculum.

---

## Key Capabilities & Acceptance Criteria Fulfilled
1. **Documented & Verified Engagement Rate Formula:**  
   $$\text{Engagement Rate (\%)} = \frac{\text{Likes} + \text{Comments} + \text{Shares}}{\text{Views}} \times 100$$
   Verified to 4 decimal places (`10/10` exact match) across Python, Oracle SQL (`NULLIF`), Excel (`IF`), Power BI DAX (`DIVIDE`), and the interactive React UI (`data/verification_10_posts.csv`, `docs/10_post_manual_verification.xlsx`).
2. **All Key Edge-Case Test Cases Handled:**
   - **Zero Views (`views = 0`):** `15` active zero-view posts safely guarded (`ER = 0.0000%`, zero division-by-zero errors).
   - **Deleted Posts:** `28` deleted/removed posts flagged (`is_deleted = 1`), audited in `VW_EDGE_CASES_AUDIT`, and excluded from active KPIs.
   - **Viral Outlier Posts:** `61` statistical viral outliers flagged via IQR Fence + Robust MAD Z-Score, with side-by-side comparison (`5.14%` mean ER with outliers vs. `5.02%` without outliers vs. `4.60%` median).
   - **Data Hygiene:** Deduplicates exact & ID collisions, drops negative metrics and bad timestamps, imputes missing values, and normalizes platform/content casing.
3. **Best Posting Day & Hour + Content Type Ranking:**
   - **Best Day:** `Saturday` (`6.70%` avg ER) | **Best Hour:** `19:00 / 7 PM` (`9.05%` avg ER) | **Top Slot:** `Saturday 19:00` (`10.89%` avg ER)
   - **Content Types Ranked (`RANK()`):** `#1 Short-Form Video` (`6.82%`), `#2 Tutorial / How-To` (`5.36%`), `#3 Live Stream` (`5.24%`), `#4 Carousel / Infographic` (`4.25%`), `#5 Podcast / Interview` (`3.75%`), `#6 Community Poll / Text` (`2.71%`).

---

## Project Structure
```text
├── backend/                     # FastAPI REST API, ETL services, SQLite/Oracle DB, Pytest suite
│   ├── app/
│   │   ├── api/                 # routes_upload, routes_posts, routes_metrics, routes_analysis
│   │   ├── schemas/             # Pydantic v2 response & request schemas
│   │   ├── services/            # data_cleaning, feature_engineering, engagement_rules, evaluation, analytics, pipeline
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   └── tests/test_pipeline.py   # Pytest edge-case, 10-post audit, & API tests
├── config/dataset_config.json   # Declarative schema, normalization & outlier thresholds
├── data/
│   ├── prepare_dataset.py       # Deterministic dataset & 10-post verification generator (seed=42)
│   ├── verification_10_posts.csv
│   ├── raw/social_media_posts_raw.csv
│   └── processed/               # cleaned_posts.csv & social_engagement.db
├── database/                    # Oracle 19c/21c/23c Star Schema SQL scripts
│   ├── 01_create_tables.sql
│   ├── 02_constraints.sql
│   ├── 03_insert_sample_data.sql
│   ├── 04_analysis_queries.sql
│   ├── 05_views.sql
│   └── 06_validation.sql
├── docs/                        # Synopsis, SRS, Data Dictionary, Insights, Excel Audit, .docx Report, Viva Guide
├── frontend/                    # React + TypeScript + Vite + Tailwind + Recharts 6-page dashboard
├── notebooks/
│   ├── engagement_analysis_pipeline.py
│   └── social_media_engagement_analysis.ipynb
├── powerbi/
│   ├── powerbi_export.csv
│   ├── dax_measures.dax
│   └── README_POWERBI.md
├── schema/
│   ├── er_diagram.md
│   └── er_diagram.png
└── docker-compose.yml
```

---

## Quick Start

### 1. Generate Dataset & Run Standalone Python Pipeline
```powershell
python data/prepare_dataset.py
python notebooks/engagement_analysis_pipeline.py
```

### 2. Run Automated Pytest Verification
```powershell
python -m pytest backend/tests/test_pipeline.py -v
```

### 3. Launch Backend API & Built-in React Dashboard
```powershell
cd backend
python -m uvicorn app.main:app --port 8000
```
- **Dashboard:** `http://127.0.0.1:8000` (served automatically when `frontend/dist` is built)
- **Swagger API Docs:** `http://127.0.0.1:8000/docs`

*(Optional Vite hot-reload dev mode in a second terminal: `cd frontend; npm install; npm run dev` -> `http://localhost:5173`)*

### 4. Docker Compose (Optional)
```powershell
docker compose up --build
```
- **Dashboard:** `http://localhost:3000` | **Swagger API Docs:** `http://localhost:8000/docs`
