# Resume, LinkedIn & Viva Quick-Reference Kit — Project 24

**Author:** Sumit Awasthi (`Roll No. 2500320101195`, `CSE-34`, `ABES Engineering College`)  
**Live App:** https://social-media-engagement-app-production.up.railway.app  
**GitHub Repo:** https://github.com/sumitawasthi2008-gif/social-media-engagement-analysis  
**Demo Video:** `docs/Project_24_Demo_Video.mp4`

---

## 1. Resume Bullet Points (Copy-Paste Ready)

**Project Header:**  
**Social Media Engagement Analysis System** | *Python, Pandas, FastAPI, Oracle/SQLite SQL, React, TypeScript, Power BI* | [GitHub](https://github.com/sumitawasthi2008-gif/social-media-engagement-analysis) • [Live Demo](https://social-media-engagement-app-production.up.railway.app)

- Built an end-to-end data analytics platform processing **2,531** multi-platform posts into an Oracle-compatible Star Schema (`FACT_POSTS` + 5 dimensions), surfacing KPIs via a FastAPI REST API and a 6-page React + TypeScript dashboard.
- Engineered deterministic Python cleaning & edge-case guards handling duplicates (`20`), negative/invalid values (`16`), deleted posts (`28` excluded from KPIs), zero-view division guards (`15` posts via `NULLIF`), and IQR/MAD viral outlier isolation (`61` posts).
- Verified Engagement Rate accuracy (`((Likes + Comments + Shares) / Views) * 100`) with a **10/10 exact match** across Python, SQL, and Excel, identifying **Saturday at 19:00 (`10.89%` ER)** as the optimal posting slot and ranking 6 content formats (`#1 Short-Form Video` at `6.82%` ER).
- Automated quality & API verification with a **Pytest** suite (`5/5` passing) and deployed the production full-stack application to **Railway**.

---

## 2. Ready-to-Post LinkedIn Announcement

> Excited to share my latest B.Tech Data Analytics project: **Social Media Engagement Analysis System**!
>
> Creators often rely on raw average engagement rates that get heavily distorted by zero-view drafts, deleted posts, and extreme viral outliers. To solve this, I built a complete end-to-end analytics pipeline and interactive web platform covering:
> - **Python Cleaning & Audit:** Cleaned `2,531` raw posts into `2,467` active records while guarding zero-view posts (`0.00%` ER), excluding `28` deleted posts, and isolating `61` viral outliers via IQR + Robust MAD Z-Score (`5.14%` mean ER with outliers vs. `5.02%` without outliers).
> - **Formula Verification:** Cross-checked Engagement Rate across Python, Oracle SQL (`NULLIF`), Excel formulas, and Power BI DAX with a `10/10` exact audit match.
> - **Oracle Star Schema & SQL Analytics:** Ranked 6 content formats (`Short-Form Video` #1 at `6.82%` ER) and mapped a 7×24 Day-by-Hour heatmap showing **Saturday at 19:00 (7 PM)** as the peak window (`10.89%` ER).
> - **Full-Stack Web App & Automated Testing:** Built with FastAPI, SQLite/Oracle SQL, React + TypeScript + Recharts, and verified with `5/5` Pytest checks.
>
> **Try the Live App:** https://social-media-engagement-app-production.up.railway.app  
> **GitHub Repository:** https://github.com/sumitawasthi2008-gif/social-media-engagement-analysis
>
> *(Attach `docs/Project_24_Demo_Video.mp4` directly to this LinkedIn post!)*
>
> `#DataAnalytics #Python #SQL #OracleSQL #PowerBI #FastAPI #React #DataEngineering #PortfolioProject`

---

## 3. 60-Second Viva Cheat Sheet (Memorize These Numbers)
- **Formula:** `((Likes + Comments + Shares) / Views) * 100`
- **Zero-Views Guard:** `NULLIF(views, 0)` in SQL, `np.where(views > 0, ..., 0.0)` in Python (`15` posts).
- **Deleted Posts:** `28` posts tagged `is_deleted = 1` and excluded from `VW_ACTIVE_POSTS`.
- **Viral Outliers:** `61` posts (`39.40%` of total views); mean ER shifts from `5.14%` to `5.02%` without outliers; median is `4.60%`.
- **Best Posting Window:** **Saturday** (`6.70%`), **19:00 / 7 PM** (`9.05%`), **Saturday 19:00** (`10.89%`).
- **#1 Content Type:** **Short-Form Video** (`6.82%` avg ER), **#2 Tutorial / How-To** (`5.36%`), **#3 Live Stream** (`5.24%`).
- **Verification:** `10/10` manual post audit match + `5/5` Pytest suite passing.
