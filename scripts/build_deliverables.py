"""Build visual ER diagram, matplotlib charts, Excel verification workbook,
Jupyter notebook, full Project 24 Word (.docx) report, and submission/ bundle.

Run from project root:
    python scripts/build_deliverables.py
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import nbformat as nbf
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd
import seaborn as sns
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.services.analytics import get_engagement_patterns, get_sql_analytics_bundle  # noqa: E402
from app.services.pipeline import pipeline_state  # noqa: E402

STUDENT_NAME = "Sumit Awasthi"
ROLL_NO = "2500320101195"
SECTION = "CSE-34"
INSTITUTE = "ABES Engineering College"
SESSION = "2026–2027"
GITHUB_URL = "https://github.com/sumitawasthi2008-gif/social-media-engagement-analysis"


def build_er_diagram_png(out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(13, 8.2), dpi=180)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(
        50, 96,
        "Oracle Star Schema — Social Media Engagement Analysis (Project 24)",
        ha="center", va="center", fontsize=14, fontweight="bold", color="#0F1F35",
    )
    ax.text(
        50, 92.2,
        "FACT_POSTS linked to DIM_TIME, DIM_PLATFORM, DIM_CONTENT_TYPE, DIM_ENGAGEMENT_TIER & DIM_INGESTION_BATCH",
        ha="center", va="center", fontsize=9.5, color="#475569",
    )

    def draw_table(x: float, y: float, w: float, h: float, title: str, cols: list[str], header_color: str) -> None:
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.4", facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=1.2
        )
        ax.add_patch(rect)
        hdr = mpatches.FancyBboxPatch(
            (x, y + h - 5.2), w, 5.2, boxstyle="round,pad=0.3", facecolor=header_color, edgecolor=header_color
        )
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 2.6, title, ha="center", va="center", fontsize=9, fontweight="bold", color="white")
        step = (h - 6.5) / max(len(cols), 1)
        for idx, c in enumerate(cols):
            ax.text(x + 1.2, y + h - 7.5 - idx * step, c, ha="left", va="center", fontsize=7.5, family="monospace", color="#1E293B")

    draw_table(
        34, 24, 32, 60,
        "FACT_POSTS",
        [
            "PK  post_id            VARCHAR2(32)",
            "FK  batch_id           VARCHAR2(64)",
            "FK  time_id            NUMBER(12)",
            "FK  platform_id        NUMBER(4)",
            "FK  content_type_id    NUMBER(4)",
            "FK  tier_id            NUMBER(4)",
            "    channel_name       VARCHAR2(100)",
            "    title              VARCHAR2(250)",
            "    views / reach      NUMBER(14)",
            "    likes / comments   NUMBER(12)",
            "    shares             NUMBER(12)",
            "    total_engagements  NUMBER(12)",
            "    engagement_rate_%  NUMBER(8,4)",
            "    is_zero_views      NUMBER(1)",
            "    is_deleted         NUMBER(1)",
            "    is_viral_outlier   NUMBER(1)",
            "    outlier_z_score    NUMBER(8,3)",
        ],
        "#0F1F35",
    )

    draw_table(
        2, 58, 25, 27,
        "DIM_TIME",
        [
            "PK  time_id        NUMBER(12)",
            "    post_date      VARCHAR2(10)",
            "    post_day_num   NUMBER(1)",
            "    post_day_name  VARCHAR2(15)",
            "    post_hour      NUMBER(2)",
            "    time_bucket    VARCHAR2(30)",
            "    is_weekend     NUMBER(1)",
            "    is_prime_time  NUMBER(1)",
        ],
        "#1E3A5F",
    )

    draw_table(
        2, 34, 25, 16,
        "DIM_PLATFORM",
        [
            "PK  platform_id    NUMBER(4)",
            "    platform_name  VARCHAR2(40)",
        ],
        "#1E3A5F",
    )

    draw_table(
        2, 10, 25, 17,
        "DIM_CONTENT_TYPE",
        [
            "PK  content_type_id   NUMBER(4)",
            "    content_type_name VARCHAR2(60)",
        ],
        "#1E3A5F",
    )

    draw_table(
        73, 56, 25, 28,
        "DIM_INGESTION_BATCH",
        [
            "PK  batch_id           VARCHAR2(64)",
            "    dataset_name       VARCHAR2(150)",
            "    total_raw_rows     NUMBER(12)",
            "    clean_rows         NUMBER(12)",
            "    active_posts       NUMBER(12)",
            "    zero_view_posts    NUMBER(12)",
            "    deleted_posts_cnt  NUMBER(12)",
            "    viral_outlier_cnt  NUMBER(12)",
            "    quality_status     VARCHAR2(20)",
        ],
        "#059669",
    )

    draw_table(
        73, 20, 25, 24,
        "DIM_ENGAGEMENT_TIER",
        [
            "PK  tier_id      NUMBER(4)",
            "    tier_name    VARCHAR2(20)",
            "    min_er_pct   NUMBER(6,2)",
            "    max_er_pct   NUMBER(6,2)",
            "    description  VARCHAR2(200)",
        ],
        "#059669",
    )

    connectors = [
        ((27, 72), (34, 72), "1 : N"),
        ((27, 42), (34, 64), "1 : N"),
        ((27, 19), (34, 59), "1 : N"),
        ((73, 71), (66, 76), "1 : N"),
        ((73, 32), (66, 54), "1 : N"),
    ]
    for (x1, y1), (x2, y2), label in connectors:
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="->", color="#64748B", lw=1.4))
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.5, label, ha="center", va="center", fontsize=7.5, fontweight="bold", color="#334155")

    plt.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def build_charts(charts_dir: Path, patterns: dict, cleaned_df: pd.DataFrame) -> dict[str, Path]:
    charts_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    hm_df = pd.DataFrame(patterns["day_hour_heatmap"])
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    piv = hm_df.pivot(index="post_day_name", columns="post_hour", values="avg_er_pct").reindex(days)

    p1 = charts_dir / "posting_day_hour_heatmap.png"
    fig, ax = plt.subplots(figsize=(12, 4.8), dpi=160)
    sns.heatmap(piv, cmap="YlGn", annot=False, linewidths=0.4, cbar_kws={"label": "Avg Engagement Rate (%)"}, ax=ax)
    ax.set_title("Best Posting Day & Hour Heatmap — Average Engagement Rate (%)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Posting Hour (00–23)")
    ax.set_ylabel("Day of Week")
    plt.tight_layout()
    fig.savefig(p1, dpi=160)
    plt.close(fig)

    ct_df = pd.DataFrame(patterns["by_content_type"]).sort_values("avg_er_pct", ascending=True)
    p2 = charts_dir / "content_type_ranking.png"
    fig, ax = plt.subplots(figsize=(9, 4.5), dpi=160)
    bars = ax.barh(ct_df["content_type"], ct_df["avg_er_pct"], color="#1E3A5F")
    for bar, val in zip(bars, ct_df["avg_er_pct"]):
        ax.text(val + 0.1, bar.get_y() + bar.get_height() / 2, f"{val:.2f}%", va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, ct_df["avg_er_pct"].max() * 1.18)
    ax.set_title("Top Content Types Ranked by Average Engagement Rate (%)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Average Engagement Rate (%)")
    plt.tight_layout()
    fig.savefig(p2, dpi=160)
    plt.close(fig)

    active = cleaned_df[(cleaned_df["is_deleted"] == 0) & (cleaned_df["is_zero_views"] == 0)].copy()
    active["cohort"] = np.where(active["is_viral_outlier"] == 1, "Viral Outliers", "Baseline Normal")
    p3 = charts_dir / "viral_outlier_impact.png"
    fig, ax = plt.subplots(figsize=(8.5, 4.4), dpi=160)
    sns.boxplot(data=active, x="cohort", y="engagement_rate_pct", hue="cohort", palette=["#0284C7", "#DC2626"], legend=False, ax=ax)
    ax.set_title("Engagement Rate Distribution: Baseline vs. Viral Outlier Posts", fontsize=12, fontweight="bold")
    ax.set_xlabel("Post Cohort")
    ax.set_ylabel("Engagement Rate (%)")
    plt.tight_layout()
    fig.savefig(p3, dpi=160)
    plt.close(fig)

    return {"heatmap": p1, "content_rank": p2, "outliers": p3}


def build_excel_verification_workbook(
    xlsx_path: Path, ver_df: pd.DataFrame, summary, quality, sql_bundle: dict
) -> None:
    xlsx_path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()

    hdr_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    hdr_font = Font(color="FFFFFF", bold=True)

    # Sheet 1: 10-Post Manual Verification with LIVE Excel Formulas
    ws1 = wb.active
    ws1.title = "10_Post_Verification"
    headers = [
        "Post ID", "Platform", "Content Type", "Published At", "Views",
        "Likes", "Comments", "Shares", "Expected Total Eng.",
        "Excel Calc Total Eng.", "Expected ER (%)", "Excel Calc ER (%)", "Exact Match?"
    ]
    ws1.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws1.cell(row=1, column=col_idx)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center")

    for r_idx, row in enumerate(ver_df.itertuples(index=False), start=2):
        ws1.append([
            row.post_id,
            row.platform,
            row.content_type,
            row.published_at,
            int(row.views),
            int(row.likes),
            int(row.comments),
            int(row.shares),
            int(row.expected_total_engagements),
            f"=F{r_idx}+G{r_idx}+H{r_idx}",
            float(row.expected_engagement_rate_pct),
            f"=ROUND(IF(E{r_idx}=0,0,(J{r_idx}/E{r_idx})*100),4)",
            f'=IF(AND(I{r_idx}=J{r_idx},ABS(K{r_idx}-L{r_idx})<0.0001),"PASS","FAIL")',
        ])

    for col in ws1.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws1.column_dimensions[col[0].column_letter].width = min(max(max_len + 4, 14), 28)

    # Sheet 2: Summary KPIs & Metadata
    ws2 = wb.create_sheet("Summary_KPIs")
    ws2.append(["Metric / Field", "Observed Value"])
    for c in (ws2["A1"], ws2["B1"]):
        c.fill = hdr_fill
        c.font = hdr_font
    kpis = [
        ("Project Title", "Project 24: Social Media Engagement Analysis System"),
        ("Submitted By", f"{STUDENT_NAME} (Roll No: {ROLL_NO}, {SECTION})"),
        ("Institute", INSTITUTE),
        ("GitHub Repository", GITHUB_URL),
        ("Dataset Name", summary.dataset_name),
        ("Active Posts (Non-Deleted)", summary.total_active_posts),
        ("Total Views", summary.total_views),
        ("Total Engagements", summary.total_engagements),
        ("Avg Engagement Rate (%) - With Outliers", summary.outlier_impact.with_outliers_mean_er_pct),
        ("Avg Engagement Rate (%) - Without Outliers", summary.outlier_impact.without_outliers_mean_er_pct),
        ("Median Engagement Rate (%)", summary.median_engagement_rate_pct),
        ("Zero-View Active Posts Guarded", summary.zero_view_posts),
        ("Deleted Posts Excluded", summary.deleted_posts_excluded),
        ("Viral Outlier Posts Flagged", summary.viral_outlier_posts),
        ("Best Posting Day", f"{summary.best_posting_day} ({summary.best_posting_day_er_pct}%)"),
        ("Best Posting Hour", f"{summary.best_posting_hour_label} ({summary.best_posting_hour_er_pct}%)"),
        ("Optimal Day+Hour Slot", summary.best_day_hour_slot),
        ("Top Content Type", f"{summary.top_content_type} ({summary.top_content_type_er_pct}%)"),
    ]
    for k, v in kpis:
        ws2.append([k, v])
    ws2.column_dimensions["A"].width = 42
    ws2.column_dimensions["B"].width = 62

    # Sheet 3: Content Type Ranking
    ws3 = wb.create_sheet("Content_Type_Ranking")
    ct_headers = ["Rank", "Content Type", "Total Posts", "Total Views", "Avg Views", "Avg ER (%)", "Avg ER w/o Outliers (%)", "Viral Posts"]
    ws3.append(ct_headers)
    for col_idx in range(1, len(ct_headers) + 1):
        c = ws3.cell(row=1, column=col_idx)
        c.fill = hdr_fill
        c.font = hdr_font
    for r in sql_bundle["content_ranking"]:
        ws3.append([
            r["er_rank"], r["content_type"], r["total_posts"], r["total_views"],
            r["avg_views"], r["avg_er_pct"], r["non_outlier_avg_er_pct"], r["viral_posts"],
        ])
    for col in ws3.columns:
        ws3.column_dimensions[col[0].column_letter].width = 22

    # Sheet 4: Best Posting Day x Hour Slots
    ws4 = wb.create_sheet("Best_Posting_Slots")
    slot_headers = ["Rank", "Day of Week", "Hour (0-23)", "Time Bucket", "Post Count", "Total Views", "Avg ER (%)"]
    ws4.append(slot_headers)
    for col_idx in range(1, len(slot_headers) + 1):
        c = ws4.cell(row=1, column=col_idx)
        c.fill = hdr_fill
        c.font = hdr_font
    for r in sql_bundle["top_posting_slots"]:
        ws4.append([
            r["slot_rank"], r["post_day_name"], r["post_hour"], r["time_bucket"],
            r["total_posts"], r["total_views"], r["avg_er_pct"],
        ])
    for col in ws4.columns:
        ws4.column_dimensions[col[0].column_letter].width = 20

    # Sheet 5: Data Quality Audit
    ws5 = wb.create_sheet("Data_Quality_Audit")
    dq_headers = ["Audit Check", "Observed Count", "Resolution / Detail"]
    ws5.append(dq_headers)
    for col_idx in range(1, len(dq_headers) + 1):
        c = ws5.cell(row=1, column=col_idx)
        c.fill = hdr_fill
        c.font = hdr_font
    for chk in quality.checks:
        ws5.append([chk.check, chk.result, chk.detail])
    ws5.column_dimensions["A"].width = 30
    ws5.column_dimensions["B"].width = 18
    ws5.column_dimensions["C"].width = 48

    wb.save(xlsx_path)


def build_jupyter_notebook(nb_path: Path) -> None:
    nb_path.parent.mkdir(parents=True, exist_ok=True)
    nb = nbf.v4.new_notebook()
    cells = [
        nbf.v4.new_markdown_cell(
            "# Project 24: Social Media Engagement Analysis\n"
            f"**Author:** {STUDENT_NAME} (Roll No. `{ROLL_NO}`, `{SECTION}`, {INSTITUTE})  \n"
            f"**GitHub:** {GITHUB_URL}  \n"
            "**Domain:** Sports and Entertainment  \n"
            "**Primary Engagement Rate Formula:** `((Likes + Comments + Shares) / Views) * 100` (with `Views == 0 -> 0.0%`)"
        ),
        nbf.v4.new_code_cell(
            "import sys\nfrom pathlib import Path\nimport pandas as pd\nimport matplotlib.pyplot as plt\nimport seaborn as sns\n\n"
            "PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\n"
            "sys.path.insert(0, str(PROJECT_ROOT / 'backend'))\n\n"
            "from app.services.pipeline import pipeline_state\n"
            "from app.services.analytics import get_engagement_patterns, get_sql_analytics_bundle\n\n"
            "summary, quality = pipeline_state.load_demo_dataset()\n"
            "print('Quality Status:', quality.status)\n"
            "print('Raw -> Clean -> Active:', quality.rows_before_cleaning, '->', quality.rows_after_cleaning, '->', summary.total_active_posts)"
        ),
        nbf.v4.new_code_cell(
            "ver10 = pipeline_state.get_ten_post_verification()\n"
            "print(f'Formula: {ver10.formula_documented}')\n"
            "print(f'10-Post Audit Passed: {ver10.passed_count}/{ver10.total_checked} (all_matched={ver10.all_matched})')\n"
            "pd.DataFrame([item.model_dump() for item in ver10.items])[['post_id', 'views', 'expected_engagement_rate_pct', 'computed_engagement_rate_pct', 'matches']]"
        ),
        nbf.v4.new_code_cell(
            "sql_bundle = get_sql_analytics_bundle()\n"
            "print('Best Day:', summary.best_posting_day, summary.best_posting_day_er_pct, '%')\n"
            "print('Best Hour:', summary.best_posting_hour_label, summary.best_posting_hour_er_pct, '%')\n"
            "print('Optimal Slot:', summary.best_day_hour_slot)\n"
            "pd.DataFrame(sql_bundle['content_ranking'])"
        ),
        nbf.v4.new_code_cell(
            "patterns = get_engagement_patterns()\n"
            "hm = pd.DataFrame(patterns['day_hour_heatmap'])\n"
            "days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']\n"
            "piv = hm.pivot(index='post_day_name', columns='post_hour', values='avg_er_pct').reindex(days)\n"
            "plt.figure(figsize=(12, 4.5))\n"
            "sns.heatmap(piv, cmap='YlGn')\n"
            "plt.title('Posting Day x Hour Avg Engagement Rate (%)')\n"
            "plt.show()"
        ),
    ]
    nb["cells"] = cells
    with nb_path.open("w", encoding="utf-8") as fh:
        nbf.write(nb, fh)


def _add_hyperlink(paragraph, url: str, text: str | None = None) -> None:
    """Attach a real clickable OOXML hyperlink to a python-docx paragraph."""
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)

    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(color)
    r_pr.append(underline)
    new_run.append(r_pr)

    t_el = OxmlElement("w:t")
    t_el.text = text or url
    new_run.append(t_el)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def _add_code_block(doc: Document, heading: str, code_text: str) -> None:
    doc.add_heading(heading, level=2)
    p = doc.add_paragraph()
    run = p.add_run(code_text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor(30, 41, 59)


def build_word_report(
    docx_path: Path,
    summary,
    quality,
    ver10,
    sql_bundle: dict,
    er_png: Path,
    chart_paths: dict[str, Path],
) -> None:
    docx_path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()

    title = doc.add_heading("SOCIAL MEDIA ENGAGEMENT ANALYSIS SYSTEM", level=0)
    title.alignment = 1
    sub = doc.add_paragraph("Project No. 24 | Sports & Entertainment Domain | B.Tech CSE – II Year (HCL Data Analytics)")
    sub.alignment = 1

    meta = doc.add_paragraph()
    meta.add_run("Submitted by: ").bold = True
    meta.add_run(f"{STUDENT_NAME}   |   ")
    meta.add_run("Roll No.: ").bold = True
    meta.add_run(f"{ROLL_NO}   |   ")
    meta.add_run("Section: ").bold = True
    meta.add_run(f"{SECTION}\n")
    meta.add_run("Institute: ").bold = True
    meta.add_run(f"{INSTITUTE}   |   ")
    meta.add_run("Academic Session: ").bold = True
    meta.add_run(f"{SESSION}\n")
    meta.add_run("GitHub Repository: ").bold = True
    _add_hyperlink(meta, GITHUB_URL, GITHUB_URL)

    # 1. Project Synopsis & Problem Statement
    doc.add_heading("1. Project Synopsis & Problem Statement", level=1)
    doc.add_paragraph(
        "Sports and entertainment creators publish hundreds of posts across YouTube, Instagram, X (Twitter), "
        "and LinkedIn without knowing which content formats or posting schedules generate genuine audience engagement. "
        "Raw post logs frequently contain zero-view drafts, deleted posts, duplicate rows, and extreme viral outliers "
        "that distort naive averages. This project builds an end-to-end Python, Oracle SQL, Power BI, Excel, and "
        "React analytics platform that cleans raw post logs, verifies the engagement rate formula across 10 sample "
        "posts, discovers the best posting day and hour, and ranks top content types."
    )

    doc.add_heading("1.1 Four Measurable Objectives & Five Business Questions", level=2)
    for obj in [
        "Objective 1: Clean 2,531 raw posts into 2,495 validated rows (handling duplicates, missing cells, negative values, bad dates, 28 deleted posts, and 15 zero-view posts).",
        "Objective 2: Document and cross-verify Engagement Rate = ((Likes + Comments + Shares) / Views) * 100 across Python, Oracle SQL, Excel, and Power BI DAX (10/10 exact match).",
        "Objective 3: Query the Oracle-compatible Star Schema using RANK()/DENSE_RANK() to identify the best posting day, hour, and ranked content types.",
        "Objective 4: Isolate 61 viral outliers using IQR + Robust MAD Z-Score and compare baseline vs. outlier-skewed metrics.",
    ]:
        doc.add_paragraph(f"• {obj}")

    doc.add_heading("1.2 Documented KPI Formulas", level=2)
    doc.add_paragraph("• Primary Engagement Rate (%): ((Likes + Comments + Shares) / Views) * 100  [Views = 0 -> 0.0000%]")
    doc.add_paragraph("• Engagement Rate by Reach (%): ((Likes + Comments + Shares) / Reach) * 100")
    doc.add_paragraph("• Weighted Engagement Score: (1 * Likes) + (2 * Comments) + (3 * Shares)")
    doc.add_paragraph("• Viral Outlier Rule: IQR Upper Fence (Q3 + 3.0 * IQR) combined with Robust MAD Z-Score >= 3.5")

    # 2. SRS Summary
    doc.add_heading("2. Software Requirements Specification (SRS)", level=1)
    srs_tbl = doc.add_table(rows=1, cols=3)
    srs_tbl.style = "Light Grid Accent 1"
    srs_hdr = srs_tbl.rows[0].cells
    srs_hdr[0].text, srs_hdr[1].text, srs_hdr[2].text = "ID", "Requirement", "Priority / Target"
    for rid, req, prio in [
        ("FR1", "Ingest raw CSV post data or custom uploaded CSV with schema validation", "High"),
        ("FR2", "Clean duplicates, negative metrics, bad timestamps, and inconsistent text casing", "High"),
        ("FR3", "Guard zero-view posts (views=0) against division-by-zero errors", "High"),
        ("FR4", "Flag deleted posts and exclude them from active KPI calculations", "High"),
        ("FR5", "Detect viral outliers (IQR + Robust MAD Z-Score) with toggle comparison", "High"),
        ("FR6", "Find best posting day, hour, and rank content types via SQL window functions", "High"),
        ("FR7", "Verify engagement rate formula across 10 reference audit posts", "High"),
        ("NFR1", "End-to-end pipeline completes < 3s and Pytest verification passes 100% (5/5)", "Measured"),
    ]:
        c = srs_tbl.add_row().cells
        c[0].text, c[1].text, c[2].text = rid, req, prio

    # 2.5 GitHub Repository & Project Structure (For HCL Portal Review)
    doc.add_heading("2.1 GitHub Repository & Project Structure", level=2)
    repo_p = doc.add_paragraph(
        "Because the HCL submission portal accepts document/data uploads without a separate description field, "
        "the complete source code, React + FastAPI web application, Oracle SQL scripts, Jupyter Notebook, "
        "and Power BI files are hosted in the public GitHub repository:\n"
        "GitHub URL: "
    )
    _add_hyperlink(repo_p, GITHUB_URL, GITHUB_URL)
    _add_code_block(
        doc,
        "Repository Directory Layout",
        """social-media-engagement-analysis/
├── backend/                     FastAPI REST API, ETL services, SQLite/Oracle DB, Pytest (5/5 passing)
├── config/dataset_config.json   Schema mapping, text normalization, and outlier detection rules
├── data/                        prepare_dataset.py, raw CSV (2,531 rows), cleaned CSV, 10-post audit
├── database/                    Oracle 19c/21c/23c DDL, constraints, sample data, queries, views, validation
├── docs/                        Synopsis, SRS, Data Dictionary, Insights, Excel audit, Viva guide, PDF/DOCX
├── frontend/                    React 18 + TypeScript + Vite + Tailwind + Recharts 6-page dashboard
├── notebooks/                   engagement_analysis_pipeline.py & social_media_engagement_analysis.ipynb
├── powerbi/                     powerbi_export.csv, dax_measures.dax, README_POWERBI.md
├── schema/                      er_diagram.md & er_diagram.png
└── submission/                  Portal-ready .pdf, .docx, .xlsx, and .csv deliverables""",
    )

    # 3. Star Schema & ER Diagram
    doc.add_heading("3. Oracle Star Schema & ER Diagram", level=1)
    doc.add_paragraph(
        "The analytical warehouse uses a Star Schema centered on FACT_POSTS linked to DIM_TIME, "
        "DIM_PLATFORM, DIM_CONTENT_TYPE, DIM_ENGAGEMENT_TIER, and DIM_INGESTION_BATCH. "
        "All Oracle DDL, constraints, sample inserts, analytical queries, views, and validation checks "
        "are stored in database/01_create_tables.sql through 06_validation.sql."
    )
    if er_png.exists():
        doc.add_picture(str(er_png), width=Inches(6.4))

    # 4. Data Quality Report
    doc.add_heading("4. Data Quality Audit & Key Test Cases", level=1)
    dq_tbl = doc.add_table(rows=1, cols=3)
    dq_tbl.style = "Light Grid Accent 1"
    dq_hdr = dq_tbl.rows[0].cells
    dq_hdr[0].text, dq_hdr[1].text, dq_hdr[2].text = "Quality Check", "Count", "Resolution"
    for chk in quality.checks:
        c = dq_tbl.add_row().cells
        c[0].text, c[1].text, c[2].text = chk.check, str(chk.result), chk.detail

    # 5. 10-Post Manual Verification
    doc.add_heading("5. 10-Post Manual Verification Audit", level=1)
    doc.add_paragraph(f"Formula: {ver10.formula_documented} | Result: {ver10.passed_count}/{ver10.total_checked} Exact Match.")
    v_tbl = doc.add_table(rows=1, cols=6)
    v_tbl.style = "Light Grid Accent 1"
    vh = v_tbl.rows[0].cells
    vh[0].text, vh[1].text, vh[2].text, vh[3].text, vh[4].text, vh[5].text = (
        "Post ID", "Platform", "Views", "Total Eng.", "Computed ER (%)", "Status"
    )
    for item in ver10.items:
        c = v_tbl.add_row().cells
        c[0].text = item.post_id
        c[1].text = item.platform
        c[2].text = f"{item.views:,}"
        c[3].text = f"{item.computed_total_engagements:,}"
        c[4].text = f"{item.computed_engagement_rate_pct:.4f}%"
        c[5].text = "MATCH" if item.matches else "FAIL"

    # 6. Analytical Results & Visual Insights
    doc.add_heading("6. Analytical Insights & Visualizations", level=1)
    doc.add_paragraph(f"• Active Posts: {summary.total_active_posts:,} | Total Views: {summary.total_views:,} | Total Engagements: {summary.total_engagements:,}")
    doc.add_paragraph(f"• Mean ER (With Outliers): {summary.outlier_impact.with_outliers_mean_er_pct:.2f}% | Mean ER (No Outliers): {summary.outlier_impact.without_outliers_mean_er_pct:.2f}% | Median ER: {summary.median_engagement_rate_pct:.2f}%")
    doc.add_paragraph(f"• Best Posting Day: {summary.best_posting_day} ({summary.best_posting_day_er_pct:.2f}% avg ER)")
    doc.add_paragraph(f"• Best Posting Hour: {summary.best_posting_hour_label} ({summary.best_posting_hour_er_pct:.2f}% avg ER)")
    doc.add_paragraph(f"• Optimal Posting Slot: {summary.best_day_hour_slot}")

    doc.add_heading("6.1 Content Types Ranked (SQL RANK())", level=2)
    ct_tbl = doc.add_table(rows=1, cols=5)
    ct_tbl.style = "Light Grid Accent 1"
    ch = ct_tbl.rows[0].cells
    ch[0].text, ch[1].text, ch[2].text, ch[3].text, ch[4].text = "Rank", "Content Type", "Posts", "Avg ER (%)", "Viral Posts"
    for r in sql_bundle["content_ranking"]:
        c = ct_tbl.add_row().cells
        c[0].text = f"#{r['er_rank']}"
        c[1].text = str(r["content_type"])
        c[2].text = str(r["total_posts"])
        c[3].text = f"{r['avg_er_pct']:.2f}%"
        c[4].text = str(r["viral_posts"])

    for title_txt, p_key in [
        ("Posting Day × Hour Heatmap", "heatmap"),
        ("Content Types Ranked by Avg Engagement Rate", "content_rank"),
        ("Baseline vs. Viral Outlier Engagement Distribution", "outliers"),
    ]:
        p = chart_paths.get(p_key)
        if p and p.exists():
            doc.add_heading(title_txt, level=2)
            doc.add_picture(str(p), width=Inches(6.2))

    # 7. Oracle SQL & DAX Reference Appendix
    doc.add_heading("7. Oracle SQL Queries, Views & Power BI DAX Reference", level=1)
    for title_txt, rel_path in [
        ("7.1 Oracle Analytical Queries (database/04_analysis_queries.sql)", "database/04_analysis_queries.sql"),
        ("7.2 Oracle Analytical Views (database/05_views.sql)", "database/05_views.sql"),
        ("7.3 Oracle Validation Checks (database/06_validation.sql)", "database/06_validation.sql"),
        ("7.4 Power BI DAX Measures (powerbi/dax_measures.dax)", "powerbi/dax_measures.dax"),
    ]:
        fpath = PROJECT_ROOT / rel_path
        if fpath.exists():
            _add_code_block(doc, title_txt, fpath.read_text(encoding="utf-8"))

    # 8. Deliverables Checklist
    doc.add_heading("8. Industry-Grade Deliverables Checklist", level=1)
    gh_p = doc.add_paragraph("✓  GitHub Repository: ")
    _add_hyperlink(gh_p, GITHUB_URL, GITHUB_URL)
    for item in [
        "Problem statement, KPI definitions & Synopsis (docs/01_PROBLEM_STATEMENT_AND_SYNOPSIS.md)",
        "Software Requirements Specification & Data Dictionary (docs/02_SRS.md, docs/03_DATA_DICTIONARY.md)",
        "Star Schema ER Diagram (schema/er_diagram.md & schema/er_diagram.png)",
        "Python ETL & Pipeline + Jupyter Notebook (backend/, notebooks/engagement_analysis_pipeline.py, .ipynb)",
        "Oracle 19c/21c/23c SQL Scripts: DDL, Constraints, Sample Load, Queries, Views, Validation (database/)",
        "Interactive 6-Page React + TypeScript Dashboard & FastAPI REST API (frontend/, backend/)",
        "Power BI Export, DAX Measures & Dashboard Guide (powerbi/powerbi_export.csv, dax_measures.dax, README_POWERBI.md)",
        "10-Post Manual Verification Excel Workbook with Live Formulas (docs/10_post_manual_verification.xlsx)",
        "Automated Pytest Edge-Case, SQL & API Test Suite — 5/5 Passed (backend/tests/test_pipeline.py)",
        "Viva Q&A & 3-Minute Demo Video Script (docs/06_VIVA_AND_DEMO_GUIDE.md)",
    ]:
        doc.add_paragraph(f"✓  {item}")

    doc.save(docx_path)


def main() -> None:
    summary, quality = pipeline_state.load_demo_dataset()
    patterns = get_engagement_patterns()
    sql_bundle = get_sql_analytics_bundle()
    ver10 = pipeline_state.get_ten_post_verification()
    ver_df = pd.read_csv(PROJECT_ROOT / "data" / "verification_10_posts.csv")

    er_png = PROJECT_ROOT / "schema" / "er_diagram.png"
    build_er_diagram_png(er_png)

    chart_paths = build_charts(PROJECT_ROOT / "docs" / "charts", patterns, pipeline_state.processed_df)

    xlsx_path = PROJECT_ROOT / "docs" / "10_post_manual_verification.xlsx"
    build_excel_verification_workbook(xlsx_path, ver_df, summary, quality, sql_bundle)

    nb_path = PROJECT_ROOT / "notebooks" / "social_media_engagement_analysis.ipynb"
    build_jupyter_notebook(nb_path)

    docx_path = PROJECT_ROOT / "docs" / "Project_24_Social_Media_Engagement_Report.docx"
    build_word_report(docx_path, summary, quality, ver10, sql_bundle, er_png, chart_paths)

    # Populate clean submission/ folder containing ONLY .docx, .xlsx, .csv (+ .pdf added via Word COM)
    sub_dir = PROJECT_ROOT / "submission"
    sub_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(docx_path, sub_dir / "Project_24_Social_Media_Engagement_Report.docx")
    shutil.copy2(xlsx_path, sub_dir / "10_post_manual_verification_and_kpis.xlsx")
    shutil.copy2(PROJECT_ROOT / "data" / "processed" / "cleaned_posts.csv", sub_dir / "cleaned_posts.csv")
    shutil.copy2(PROJECT_ROOT / "powerbi" / "powerbi_export.csv", sub_dir / "powerbi_export.csv")
    shutil.copy2(PROJECT_ROOT / "data" / "verification_10_posts.csv", sub_dir / "verification_10_posts.csv")

    print("Generated all deliverables and populated submission/ directory.")


if __name__ == "__main__":
    main()
