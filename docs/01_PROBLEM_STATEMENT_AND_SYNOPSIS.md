# 1. Problem Statement, KPI Definitions & Project Synopsis (P1 & P2)

**Project No.:** 24  
**Professional Project Title:** Social Media Engagement Analysis System  
**Domain:** Sports and Entertainment  
**Academic Level:** B.Tech CSE — II Year (HCL Data Analytics Program)  
**Student Name:** Sumit Awasthi | **Roll No.:** 2500320101195 | **Section:** CSE-34  
**Institute:** ABES Engineering College | **Academic Session:** 2026–2027  
**GitHub Repository:** https://github.com/sumitawasthi2008-gif/social-media-engagement-analysis

---

## 1.1 Problem Statement (3-Sentence Definition)
Sports and entertainment creators publish hundreds of posts across YouTube, Instagram, X, and LinkedIn without knowing which content formats or posting schedules generate genuine audience engagement. Raw post logs frequently contain zero-view drafts, deleted posts, duplicate entries, and extreme viral outliers that distort naive averages if left uncleaned. This project builds an end-to-end Python, Oracle SQL, Power BI, and React analytics pipeline that cleans post data, documents and verifies the engagement rate formula across 10 sample posts, identifies the best posting day and hour, and ranks top content types accurately.

## 1.2 Four Measurable Objectives
1. **Data Cleaning & Edge-Case Handling:** Ingest and clean raw social media post logs (`2,531` rows -> `2,495` valid rows), explicitly resolving exact duplicates (`14`), duplicate IDs (`6`), missing values (`24`), negative metrics (`10`), invalid timestamps (`6`), deleted posts (`28` excluded from KPIs), and zero-view posts (`15` guarded against division by zero).
2. **Formula Documentation & 10-Post Verification:** Implement and document `Engagement Rate (%) = ((Likes + Comments + Shares) / Views) * 100` across Python, Oracle SQL (`NULLIF`), Excel, and Power BI DAX, achieving `10/10` (`100%`) exact agreement on a hand-verified 10-post audit set.
3. **Optimal Posting Window & Content Ranking:** Query an Oracle-compatible Star Schema (`FACT_POSTS` + 5 dimensions) using SQL window functions (`RANK()`, `DENSE_RANK()`) to identify the best posting day (`Saturday`, `6.70%` avg ER), best hour (`19:00` / 7 PM, `9.05%` avg ER), and ranked content types (`#1 Short-Form Video` at `6.82%` avg ER).
4. **Outlier Isolation & Multi-Tool Reporting:** Detect statistical viral outliers (`61` posts via IQR + Robust MAD Z-Score) and deliver an interactive 6-page React dashboard, Power BI export + DAX model, Excel verification workbook, and complete project report.

## 1.3 Five Business Questions Answered
1. What is the true baseline engagement rate across active posts, and how much do viral outliers skew the mean (`5.14%` with outliers vs. `5.02%` without outliers; `4.60%` median)?
2. Which day of the week and hour of the day yield the highest engagement rate (`Saturday` at `19:00`, `10.89%` avg ER)?
3. How do content formats (`Short-Form Video`, `Tutorial / How-To`, `Live Stream`, `Carousel / Infographic`, `Podcast / Interview`, `Community Poll / Text`) rank by engagement rate versus total views?
4. How are zero-view posts and deleted posts isolated so they neither crash calculations nor inflate/deflate KPIs?
5. Which platform delivers the highest engagement efficiency for Sports & Entertainment creators?

## 1.4 KPI Definitions
| KPI Name | Exact Formula | Handling / Notes |
|---|---|---|
| **Total Engagements** | `Likes + Comments + Shares` | Missing interaction values imputed to `0` |
| **Engagement Rate by Views (%)** | `((Likes + Comments + Shares) / Views) * 100` | Guarded: if `Views = 0`, `ER = 0.0000%` (`NULLIF(views, 0)`) |
| **Engagement Rate by Reach (%)** | `((Likes + Comments + Shares) / Reach) * 100` | Measures interaction rate over unique reach |
| **Weighted Engagement Score** | `(1 * Likes) + (2 * Comments) + (3 * Shares)` | Weights higher-effort interactions (shares/comments) |
| **Viral Outlier Flag** | `(Views > Q3 + 3*IQR AND Z >= 3.5)` OR `(Views >= 5000 AND ER >= 10% AND Z >= 3.5)` | Robust MAD Z-Score avoids outlier masking |

## 1.5 One-Page Project Synopsis
- **Scope (In-Scope):** Multi-platform post ingestion (`YouTube`, `Instagram`, `X`, `LinkedIn`), Python cleaning & audit reporting, Oracle/SQLite Star Schema DDL & analytical views, 10-post manual verification in Excel/Python/SQL, viral outlier sensitivity toggle, React + FastAPI dashboard, and Power BI export + DAX guide.
- **Scope (Out-of-Scope):** Live paid social media API scraping (OAuth), automated ad-spend bidding, and NLP sentiment modeling on raw comment text.
- **Data Source:** Deterministic reproducible Sports & Entertainment dataset (`data/raw/social_media_posts_raw.csv`, `2,531` rows) + custom CSV upload support; compatible with public Kaggle YouTube Trending & Social Media Engagement schemas.
- **Tools & Technologies:** Python 3.13 (`pandas`, `numpy`, `fastapi`, `pytest`, `matplotlib`, `seaborn`, `openpyxl`, `python-docx`), Oracle 19c/21c/23c SQL & SQLite, Power BI Desktop (DAX + Power Query), Microsoft Excel, React 18 + TypeScript + Recharts + Tailwind CSS, Docker.

### 6-Week Execution Plan
| Week | Milestone | Key Outputs |
|---|---|---|
| Week 1 | Problem Definition, Synopsis & SRS | Problem statement, KPI formulas, FR/NFR tables |
| Week 2 | Dataset Design, 10-Post Audit & Data Dictionary | `prepare_dataset.py`, `verification_10_posts.csv`, Data Dictionary |
| Week 3 | Python Cleaning & Feature Engineering | `data_cleaning.py`, `feature_engineering.py`, `engagement_rules.py` |
| Week 4 | Oracle Star Schema & SQL Views | `01_create_tables.sql` .. `06_validation.sql`, ER diagram |
| Week 5 | FastAPI Backend, React Dashboard & Power BI Kit | 6-page web app, `powerbi_export.csv`, `dax_measures.dax` |
| Week 6 | Pytest Verification, Excel Route, Report & Viva Prep | 100% passing tests, `.xlsx`, `.ipynb`, `.docx` report, demo guide |

- **Expected Outcome:** A production-style, fully auditable analytics platform that turns raw social media logs into clean star-schema records, verified engagement KPIs, optimal posting schedules, and executive-ready BI deliverables.
