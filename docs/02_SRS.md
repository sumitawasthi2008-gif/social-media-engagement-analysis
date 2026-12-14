# 2. Software Requirements Specification (SRS) — P3

## 2.1 Introduction
This Software Requirements Specification (SRS) defines the functional, non-functional, data, and acceptance requirements for the **Social Media Engagement Analysis System (Project 24)**. It serves as the engineering blueprint for the Python ETL pipeline, Oracle/SQLite star-schema warehouse, FastAPI backend, React dashboard, Excel verifier, and Power BI reporting layer.

## 2.2 Overall Description
- **Target Users:**
  1. *Content Strategists & Creators:* Identify the best posting day/hour and top-performing content formats.
  2. *Data Analysts & BI Engineers:* Audit data quality, verify engagement formulas, query Oracle/SQLite views, and refresh Power BI reports.
  3. *Faculty / HCL Evaluators:* Inspect SRS compliance, test-case coverage, 10-post verification accuracy, and project deliverables.
- **Assumptions:** Input CSVs contain post identifiers, timestamps, view counts, and interaction metrics (`likes`, `comments`, `shares`). Missing optional metadata (`channel_name`, `category`) is safely defaulted.
- **Constraints:** Live external social APIs are not queried at runtime; local runs mirror the Oracle 19c/21c/23c star schema in SQLite while keeping Oracle SQL DDL/views 100% compatible.

## 2.3 Functional Requirements
| ID | Requirement Description | Priority |
|---|---|---|
| **FR1** | Ingest CSV post data (default demo dataset or user-uploaded CSV) with case-insensitive column mapping. | High |
| **FR2** | Clean exact duplicates, duplicate `post_id` collisions, negative metrics, unparseable dates, and inconsistent platform/content casing. | High |
| **FR3** | Detect and flag `views = 0` posts (`is_zero_views = 1`) and guard Engagement Rate calculation (`ER = 0.0%`, zero division error prevented). | High |
| **FR4** | Detect and flag `Deleted` posts (`status = 'Deleted'` or `[deleted]` title) and exclude them from active KPIs while retaining them in audit views. | High |
| **FR5** | Detect statistical viral outlier posts (`is_viral_outlier = 1`) using IQR upper fence and Robust MAD Z-Score, and compare KPIs with vs. without outliers. | High |
| **FR6** | Compute temporal features (`post_day_name`, `post_hour`, `time_bucket`, `is_weekend`, `is_prime_time`) and build a 7×24 Day-by-Hour engagement heatmap. | High |
| **FR7** | Persist cleaned facts and dimensions into an Oracle-compatible Star Schema (`FACT_POSTS` + 5 dimension tables) and analytical views. | High |
| **FR8** | Rank content types using SQL `RANK()` window functions and identify the best posting day, hour, and `(day, hour)` slot. | High |
| **FR9** | Provide an automated 10-post verification check comparing computed ER against hand-calculated expected ER (`verification_10_posts.csv`). | High |
| **FR10** | Export cleaned CSV (`cleaned_posts.csv`) and Power BI-ready dataset (`powerbi_export.csv`) from both CLI and web UI. | Medium |

## 2.4 Non-Functional Requirements
| ID | Requirement | Target / How Measured |
|---|---|---|
| **NFR1** | **Performance:** Pipeline ingestion + cleaning + SQL persistence for 2,500+ rows | Completes in `< 3.0 seconds` (measured via Pytest & script timing). |
| **NFR2** | **Accuracy:** Engagement Rate calculation precision | Exact match to 4 decimal places (`< 1e-4` tolerance) on all 10 verification posts. |
| **NFR3** | **Reliability:** Zero crashes on edge-case inputs (`views = 0`, empty CSV, NaNs) | Verified via automated Pytest suite (`100%` pass rate). |
| **NFR4** | **Portability:** Database & deployment compatibility | Oracle 19c/21c/23c SQL scripts + SQLite mirror + Docker Compose setup. |
| **NFR5** | **Usability:** Interactive dashboard filtering & inspection | 6-page React UI with instant search, slicers, and per-post formula breakdown modal. |
| **NFR6** | **Maintainability:** Modular architecture & schema-driven config | Externalized rules/mappings in `config/dataset_config.json` and typed Pydantic v2 schemas. |

## 2.5 Data Requirements & Acceptance Criteria
1. **Engagement Rate Formula Documented & Correct:** Primary formula `((Likes + Comments + Shares) / Views) * 100` matches across Python, SQL (`NULLIF`), Excel, and DAX.
2. **10-Post Manual Audit:** `10/10` verification posts match expected `total_engagements` and `engagement_rate_pct`.
3. **Best Posting Day & Hour Found:** Explicitly computed and displayed in SQL views, Python CLI, Excel, Power BI, and React heatmap.
4. **Top Content Types Ranked:** Ranked 1..6 via SQL `RANK()` with post counts, views, and outlier counts.
