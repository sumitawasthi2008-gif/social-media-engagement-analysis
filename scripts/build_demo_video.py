"""Generate an HD (1920x1080) narrated MP4 demo video for Project 24.

Produces:
    docs/Project_24_Demo_Video.mp4

Run from project root:
    python scripts/build_demo_video.py
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRATCH_DIR = PROJECT_ROOT / "docs" / "_video_tmp"
OUT_MP4 = PROJECT_ROOT / "docs" / "Project_24_Demo_Video.mp4"

W, H = 1920, 1080
NAVY_DARK = (15, 31, 53)
NAVY = (30, 58, 95)
EMERALD = (5, 150, 105)
AMBER = (217, 119, 6)
ROSE = (220, 38, 38)
INDIGO = (79, 70, 229)
SLATE_BG = (248, 250, 252)
WHITE = (255, 255, 255)
TEXT_DARK = (15, 23, 42)
TEXT_MUTED = (71, 85, 105)
BORDER = (203, 213, 225)

LIVE_URL = "https://social-media-engagement-app-production.up.railway.app"
GITHUB_URL = "https://github.com/sumitawasthi2008-gif/social-media-engagement-analysis"


def load_font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = []
    if mono:
        candidates = ["C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf"]
    elif bold:
        candidates = ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
    else:
        candidates = ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size=size)
    return ImageFont.load_default()


F_HERO = load_font(54, bold=True)
F_H1 = load_font(38, bold=True)
F_H2 = load_font(28, bold=True)
F_BODY = load_font(23)
F_BODY_B = load_font(23, bold=True)
F_SMALL = load_font(19)
F_MONO = load_font(20, mono=True)
F_KPI = load_font(44, bold=True)


def draw_wrapped_text(
    draw: ImageDraw.ImageDraw, text: str, x: int, y: int, max_w: int, font: ImageFont.ImageFont, fill: tuple, line_gap: int = 10
) -> int:
    words = text.split(" ")
    lines: list[str] = []
    curr = ""
    for w in words:
        test = f"{curr} {w}".strip()
        if draw.textlength(test, font=font) <= max_w:
            curr = test
        else:
            if curr:
                lines.append(curr)
            curr = w
    if curr:
        lines.append(curr)

    cur_y = y
    for line in lines:
        draw.text((x, cur_y), line, font=font, fill=fill)
        cur_y += int(font.size * 1.28) + line_gap
    return cur_y


def base_frame(slide_num: int, total_slides: int, title: str, subtitle: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), SLATE_BG)
    draw = ImageDraw.Draw(img)

    # Top Header Bar
    draw.rectangle([0, 0, W, 118], fill=NAVY_DARK)
    draw.rectangle([0, 114, W, 120], fill=EMERALD)
    draw.text((64, 24), title, font=F_H1, fill=WHITE)
    draw.text((64, 74), subtitle, font=F_SMALL, fill=(203, 213, 225))

    badge_txt = f"Project 24  |  Slide {slide_num} / {total_slides}"
    bw = int(draw.textlength(badge_txt, font=F_SMALL)) + 36
    draw.rounded_rectangle([W - bw - 56, 36, W - 56, 80], radius=12, fill=NAVY)
    draw.text((W - bw - 38, 46), badge_txt, font=F_SMALL, fill=WHITE)

    # Bottom Footer Bar
    draw.rectangle([0, H - 56, W, H], fill=WHITE)
    draw.line([0, H - 56, W, H - 56], fill=BORDER, width=2)
    draw.text(
        (64, H - 39),
        "Sumit Awasthi (Roll No. 2500320101195, CSE-34, ABES Engineering College)  •  Live: " + LIVE_URL,
        font=F_SMALL,
        fill=TEXT_MUTED,
    )
    prog_w = int((W * slide_num) / total_slides)
    draw.rectangle([0, H - 6, prog_w, H], fill=EMERALD)
    return img, draw


def draw_kpi_card(
    draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, label: str, val: str, sub: str, accent: tuple
) -> None:
    draw.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=WHITE, outline=BORDER, width=2)
    draw.rounded_rectangle([x, y, x + w, y + 10], radius=4, fill=accent)
    draw.text((x + 24, y + 26), label.upper(), font=F_SMALL, fill=TEXT_MUTED)
    draw.text((x + 24, y + 66), val, font=F_KPI, fill=TEXT_DARK)
    draw.text((x + 24, y + 132), sub, font=F_SMALL, fill=TEXT_MUTED)


def paste_centered(img: Image.Image, src_path: Path, box: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    pic = Image.open(src_path).convert("RGB")
    ratio = min(bw / pic.width, bh / pic.height)
    nw, nh = int(pic.width * ratio), int(pic.height * ratio)
    pic = pic.resize((nw, nh), Image.Resampling.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    img.paste(pic, (px, py))


def render_slides(out_dir: Path) -> list[tuple[Path, str]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    slides_spec: list[tuple[str, Image.Image]] = []

    # --- Slide 1: Title & Problem Statement ---
    img, d = base_frame(1, 8, "Social Media Engagement Analysis System", "Project No. 24  •  Sports & Entertainment Domain  •  HCL Data Analytics")
    d.rounded_rectangle([64, 154, W - 64, 420], radius=20, fill=NAVY_DARK)
    d.text((104, 190), "End-to-End Python, Oracle SQL, FastAPI, React & Power BI Platform", font=F_H1, fill=WHITE)
    draw_wrapped_text(
        d,
        "Sports and entertainment creators publish across YouTube, Instagram, X, and LinkedIn without knowing which content formats or posting schedules drive real engagement. Raw logs contain zero-view drafts, deleted posts, duplicates, and mega-viral outliers that skew naive averages.",
        104, 260, W - 220, F_BODY, (226, 232, 240), 6,
    )
    d.rounded_rectangle([64, 456, 930, 980], radius=18, fill=WHITE, outline=BORDER, width=2)
    d.text((100, 488), "Documented Engagement Rate Formula", font=F_H2, fill=NAVY)
    d.rounded_rectangle([100, 542, 894, 622], radius=12, fill=(236, 253, 245), outline=EMERALD, width=2)
    d.text((124, 568), "ER (%) = ((Likes + Comments + Shares) / Views) * 100", font=F_MONO, fill=(6, 95, 70))
    bullets = [
        "• Zero-View Guard: Views = 0 safely returns 0.0000% (NULLIF in SQL).",
        "• Deleted Posts: Flagged and excluded from active KPI rankings.",
        "• Viral Outliers: Flagged via IQR fence + Robust MAD Z-Score.",
        "• 10-Post Audit: Cross-checked in Python, SQL, and Excel (10/10 match).",
    ]
    cy = 656
    for b in bullets:
        d.text((100, cy), b, font=F_BODY, fill=TEXT_DARK)
        cy += 64

    d.rounded_rectangle([966, 456, W - 64, 980], radius=18, fill=WHITE, outline=BORDER, width=2)
    d.text((1002, 488), "Author & Project Links", font=F_H2, fill=NAVY)
    info_items = [
        ("Student", "Sumit Awasthi (Roll No. 2500320101195)"),
        ("Section & Institute", "CSE-34  |  ABES Engineering College"),
        ("Tech Stack", "Python 3.13, Pandas, FastAPI, Oracle/SQLite, React, Power BI"),
        ("GitHub Repository", GITHUB_URL),
        ("Live Railway App", LIVE_URL),
    ]
    cy = 556
    for k, v in info_items:
        d.text((1002, cy), k, font=F_SMALL, fill=TEXT_MUTED)
        d.text((1002, cy + 26), v, font=F_SMALL if "http" in v else F_BODY_B, fill=EMERALD if "railway" in v else TEXT_DARK)
        cy += 82
    p1 = out_dir / "slide_01.png"
    img.save(p1)
    slides_spec.append((
        p1,
        "Welcome to the Social Media Engagement Analysis System, Project 24, built by Sumit Awasthi. "
        "This end-to-end data analytics platform cleans raw social media logs, documents and verifies the engagement rate formula, "
        "handles zero-view and deleted-post edge cases, detects viral outliers, and identifies the best posting day, hour, and top content types."
    ))

    # --- Slide 2: Executive KPIs ---
    img, d = base_frame(2, 8, "Executive Overview & Verified KPIs", "Observed metrics across 2,467 active Sports & Entertainment posts")
    cards = [
        ("Active Posts", "2,467", "28 deleted excluded • 15 zero-view guarded", NAVY),
        ("Total Views", "62,935,172", "6,017,978 total likes, comments & shares", INDIGO),
        ("Avg Engagement Rate", "5.14%", "Median: 4.60%  |  Without Outliers: 5.02%", EMERALD),
        ("Viral Outlier Posts", "61", "39.40% of total views  |  IQR + MAD Z >= 3.5", ROSE),
        ("Best Posting Day", "Saturday", "6.70% average engagement rate", NAVY),
        ("Best Posting Hour", "19:00 (7 PM)", "9.05% peak hourly engagement rate", AMBER),
        ("Optimal Day + Hour", "Sat 19:00", "10.89% average engagement rate", EMERALD),
        ("Top Content Type", "Short-Form Video", "Ranked #1 at 6.82% avg ER (705 posts)", INDIGO),
    ]
    cw, ch, gap = 428, 185, 26
    for idx, (lbl, val, sub, acc) in enumerate(cards):
        col = idx % 4
        row = idx // 4
        x = 64 + col * (cw + gap)
        y = 160 + row * (ch + 28)
        draw_kpi_card(d, x, y, cw, ch, lbl, val, sub, acc)

    d.rounded_rectangle([64, 592, W - 64, 980], radius=18, fill=WHITE, outline=BORDER, width=2)
    d.text((100, 624), "Automated Insights Summary", font=F_H2, fill=NAVY)
    insights = [
        "1. Baseline vs. Outliers: Removing 61 mega-viral outliers shifts mean ER from 5.14% to 5.02%, proving why median (4.60%) matters.",
        "2. Prime Engagement Window: Weekend evenings dominate — Saturday at 7 PM reaches 10.89% average engagement rate.",
        "3. Format Strategy: Short-Form Video leads engagement efficiency (6.82%), followed by Tutorial / How-To (5.36%) and Live Stream (5.24%).",
        "4. Multi-Platform Efficiency: X (Twitter) achieves 5.22% avg ER, while YouTube drives the largest view volume and viral hits.",
    ]
    cy = 684
    for ins in insights:
        d.text((100, cy), ins, font=F_BODY, fill=TEXT_DARK)
        cy += 68
    p2 = out_dir / "slide_02.png"
    img.save(p2)
    slides_spec.append((
        p2,
        "On the Executive Overview, the pipeline processed 2,467 active posts generating nearly 63 million views and over 6 million total interactions. "
        "The average engagement rate is 5.14 percent, with a median of 4.60 percent. "
        "Saturday is the best posting day at 6.70 percent, 7 PM is the peak hour at 9.05 percent, and Short-Form Video ranks number one among all content types."
    ))

    # --- Slide 3: Data Quality & Key Edge Cases ---
    img, d = base_frame(3, 8, "Python Cleaning & Edge-Case Handling", "Auditable data-quality pipeline in backend/app/services/data_cleaning.py")
    rows = [
        ("Total Raw Input Rows", "2,531", "Loaded deterministically from data/raw/social_media_posts_raw.csv", NAVY),
        ("Exact Duplicates & ID Collisions", "20", "14 exact duplicate rows + 6 duplicate post_id rows removed", AMBER),
        ("Invalid Timestamps & Negatives", "16", "6 unparseable dates + 10 negative metric rows dropped", ROSE),
        ("Missing Values Imputed", "24", "Missing likes/comments/shares imputed to 0; channel defaulted", INDIGO),
        ("Deleted Posts Flagged", "28", "Tagged is_deleted = 1 and excluded from active KPI calculations", ROSE),
        ("Zero-View Active Posts", "15", "Tagged is_zero_views = 1; division-by-zero guarded (ER = 0.00%)", AMBER),
        ("Clean Active Posts Stored", "2,467", "2,495 clean warehouse rows (2,467 active + 28 audited deleted)", EMERALD),
    ]
    y = 160
    for chk, cnt, desc, acc in rows:
        d.rounded_rectangle([64, y, W - 64, y + 104], radius=14, fill=WHITE, outline=BORDER, width=2)
        d.rounded_rectangle([64, y, 80, y + 104], radius=4, fill=acc)
        d.text((110, y + 20), chk, font=F_H2, fill=TEXT_DARK)
        d.text((110, y + 60), desc, font=F_SMALL, fill=TEXT_MUTED)
        d.text((W - 260, y + 28), cnt, font=F_KPI, fill=acc)
        y += 118
    p3 = out_dir / "slide_03.png"
    img.save(p3)
    slides_spec.append((
        p3,
        "During Python ingestion and cleaning, 2,531 raw records are audited and cleaned down to 2,495 warehouse rows and 2,467 active posts. "
        "We drop exact duplicates, duplicate IDs, negative metrics, and invalid dates, normalize inconsistent casing, exclude 28 deleted posts from KPIs, "
        "and safely guard 15 zero-view posts so engagement rate never raises a division by zero error."
    ))

    # --- Slide 4: 10-Post Manual Verification ---
    img, d = base_frame(4, 8, "10-Post Manual Verification Audit", "10/10 Exact Match across Python, Oracle SQL, FastAPI, and Excel")
    d.rounded_rectangle([64, 152, W - 64, 980], radius=18, fill=WHITE, outline=BORDER, width=2)
    headers = ["Post ID", "Platform", "Content Type", "Views", "Likes / Comm / Shares", "Expected ER", "Computed ER", "Status"]
    col_x = [96, 236, 404, 684, 864, 1214, 1434, 1674]
    d.rounded_rectangle([84, 174, W - 84, 232], radius=10, fill=NAVY_DARK)
    for hx, htxt in zip(col_x, headers):
        d.text((hx, 190), htxt, font=F_BODY_B, fill=WHITE)

    ver_rows = [
        ("VER-001", "YouTube", "Short-Form Video", "25,000", "1,600 / 240 / 160", "8.0000%", "8.0000%", "MATCH"),
        ("VER-002", "YouTube", "Tutorial / How-To", "18,000", "820 / 145 / 115", "6.0000%", "6.0000%", "MATCH"),
        ("VER-003", "Instagram", "Short-Form Video", "42,000", "2,950 / 410 / 420", "9.0000%", "9.0000%", "MATCH"),
        ("VER-004", "Instagram", "Carousel", "12,500", "480 / 65 / 80", "5.0000%", "5.0000%", "MATCH"),
        ("VER-005", "X (Twitter)", "Community Poll", "8,400", "175 / 42 / 35", "3.0000%", "3.0000%", "MATCH"),
        ("VER-006", "LinkedIn", "Tutorial / How-To", "9,600", "310 / 58 / 64", "4.5000%", "4.5000%", "MATCH"),
        ("VER-007", "YouTube", "Live Stream", "65,000", "3,100 / 680 / 250", "6.2000%", "6.2000%", "MATCH"),
        ("VER-008", "YouTube", "Podcast", "15,000", "420 / 95 / 55", "3.8000%", "3.8000%", "MATCH"),
        ("VER-009", "Instagram", "Zero-View Edge Case", "0", "0 / 0 / 0", "0.0000%", "0.0000%", "MATCH"),
        ("VER-010", "YouTube", "Viral Outlier Case", "850,000", "92k / 18.5k / 25.5k", "16.0000%", "16.0000%", "MATCH"),
    ]
    ry = 252
    for idx, r in enumerate(ver_rows):
        if idx % 2 == 1:
            d.rectangle([84, ry - 6, W - 84, ry + 54], fill=(241, 245, 249))
        for cx, val in zip(col_x, r):
            col_fill = EMERALD if val == "MATCH" else (AMBER if r[0] == "VER-009" and cx == col_x[2] else TEXT_DARK)
            d.text((cx, ry + 8), val, font=F_BODY_B if val in ("MATCH", r[0]) else F_BODY, fill=col_fill)
        ry += 68
    p4 = out_dir / "slide_04.png"
    img.save(p4)
    slides_spec.append((
        p4,
        "To satisfy the manual verification acceptance criterion, 10 reference posts including a zero-views edge case and a viral outlier post "
        "were hand-calculated in Excel and cross-checked against Python and SQL. Every single post achieved a 100 percent exact match to four decimal places."
    ))

    # --- Slide 5: Best Posting Day & Hour Heatmap ---
    img, d = base_frame(5, 8, "Best Posting Day & Hour Heatmap", "7 × 24 Engagement Rate Matrix identifying optimal creator publish windows")
    d.rounded_rectangle([64, 154, W - 64, 830], radius=18, fill=WHITE, outline=BORDER, width=2)
    paste_centered(img, PROJECT_ROOT / "docs" / "charts" / "posting_day_hour_heatmap.png", (90, 174, W - 90, 810))
    d.rounded_rectangle([64, 854, W - 64, 980], radius=16, fill=NAVY_DARK)
    d.text((100, 886), "Optimal Posting Window: Saturday at 19:00 (7:00 PM)  —  10.89% Average Engagement Rate", font=F_H2, fill=(52, 211, 153))
    d.text((100, 932), "Best Day Overall: Saturday (6.70% avg ER)   •   Best Hour Overall: 19:00 / 7 PM (9.05% avg ER)", font=F_BODY, fill=WHITE)
    p5 = out_dir / "slide_05.png"
    img.save(p5)
    slides_spec.append((
        p5,
        "Our 7 by 24 day-by-hour heatmap clearly reveals when audiences engage most. "
        "Evening hours between 6 PM and 9 PM outperform morning hours across every day of the week, peaking on Saturday at 7 PM with 10.89 percent average engagement rate."
    ))

    # --- Slide 6: Content Type Ranking & Outlier Impact ---
    img, d = base_frame(6, 8, "Content Types Ranked & Viral Outlier Impact", "SQL RANK() performance leaderboard vs. statistical outlier box-plot comparison")
    d.rounded_rectangle([64, 154, 944, 830], radius=18, fill=WHITE, outline=BORDER, width=2)
    paste_centered(img, PROJECT_ROOT / "docs" / "charts" / "content_type_ranking.png", (84, 174, 924, 810))
    d.rounded_rectangle([976, 154, W - 64, 830], radius=18, fill=WHITE, outline=BORDER, width=2)
    paste_centered(img, PROJECT_ROOT / "docs" / "charts" / "viral_outlier_impact.png", (996, 174, W - 84, 810))
    d.rounded_rectangle([64, 854, W - 64, 980], radius=16, fill=WHITE, outline=BORDER, width=2)
    d.text((100, 882), "#1 Short-Form Video (6.82% ER)  |  #2 Tutorial / How-To (5.36% ER)  |  #3 Live Stream (5.24% ER)", font=F_H2, fill=NAVY)
    d.text((100, 930), "61 viral outliers contribute 39.40% of total views — isolating them keeps baseline planning accurate (5.02% vs 5.14%).", font=F_BODY, fill=TEXT_MUTED)
    p6 = out_dir / "slide_06.png"
    img.save(p6)
    slides_spec.append((
        p6,
        "Ranking all six content formats with SQL window functions shows Short-Form Video in first place at 6.82 percent engagement, "
        "followed by Tutorials at 5.36 percent and Live Streams at 5.24 percent. On the right, isolating the 61 viral outliers shows how they contribute nearly 40 percent of all views."
    ))

    # --- Slide 7: Oracle Star Schema & SQL Analytics ---
    img, d = base_frame(7, 8, "Oracle 19c/21c/23c Star Schema & SQL Views", "FACT_POSTS joined to 5 Dimension Tables  •  database/01_create_tables.sql .. 06_validation.sql")
    d.rounded_rectangle([64, 154, 1280, 980], radius=18, fill=WHITE, outline=BORDER, width=2)
    paste_centered(img, PROJECT_ROOT / "schema" / "er_diagram.png", (84, 174, 1260, 960))
    d.rounded_rectangle([1310, 154, W - 64, 980], radius=18, fill=WHITE, outline=BORDER, width=2)
    d.text((1346, 190), "SQL Scripts & Views", font=F_H2, fill=NAVY)
    sql_notes = [
        ("01_create_tables.sql", "6 star-schema DDL tables"),
        ("02_constraints.sql", "PKs, FKs, CHECKs & indexes"),
        ("03_insert_sample_data.sql", "10 audit + edge-case rows"),
        ("04_analysis_queries.sql", "RANK, DENSE_RANK, MEDIAN"),
        ("05_views.sql", "6 analytical BI views"),
        ("06_validation.sql", "0 orphan keys, 0 mismatches"),
        ("Power BI DAX Kit", "powerbi_export.csv + measures"),
    ]
    cy = 258
    for fname, fdesc in sql_notes:
        d.text((1346, cy), fname, font=F_MONO, fill=EMERALD)
        d.text((1346, cy + 30), fdesc, font=F_SMALL, fill=TEXT_MUTED)
        cy += 92
    p7 = out_dir / "slide_07.png"
    img.save(p7)
    slides_spec.append((
        p7,
        "The analytical warehouse uses an Oracle-compatible Star Schema centered on FACT_POSTS and five dimension tables. "
        "Six SQL scripts cover table DDL, foreign key constraints, sample data, ranking queries, analytical views, and automated post-load validation checks."
    ))

    # --- Slide 8: Live Deployment, Tests & Deliverables ---
    img, d = base_frame(8, 8, "Live Railway Deployment, Pytest & Deliverables", "Production Full-Stack App + Automated Verification")
    d.rounded_rectangle([64, 160, 944, 540], radius=18, fill=WHITE, outline=BORDER, width=2)
    d.text((100, 196), "Pytest Verification (5 / 5 Passed)", font=F_H2, fill=EMERALD)
    tests = [
        "✓  Zero views, deleted posts, viral outliers & duplicates test",
        "✓  Empty CSV structural validation error test",
        "✓  10-post manual verification 100% exact match test",
        "✓  FastAPI end-to-end REST & export endpoints test",
        "✓  SQL star-schema integrity & zero orphan keys test",
    ]
    cy = 256
    for t in tests:
        d.text((100, cy), t, font=F_BODY, fill=TEXT_DARK)
        cy += 52

    d.rounded_rectangle([976, 160, W - 64, 540], radius=18, fill=NAVY_DARK)
    d.text((1012, 196), "Live Deployment & Codebase", font=F_H2, fill=WHITE)
    d.text((1012, 266), "Live Dashboard (Railway):", font=F_SMALL, fill=(148, 163, 184))
    d.text((1012, 296), LIVE_URL, font=F_SMALL, fill=(52, 211, 153))
    d.text((1012, 356), "Swagger API Docs:", font=F_SMALL, fill=(148, 163, 184))
    d.text((1012, 386), LIVE_URL + "/docs", font=F_SMALL, fill=(147, 197, 253))
    d.text((1012, 446), "GitHub Repository:", font=F_SMALL, fill=(148, 163, 184))
    d.text((1012, 476), GITHUB_URL, font=F_SMALL, fill=WHITE)

    d.rounded_rectangle([64, 576, W - 64, 980], radius=18, fill=WHITE, outline=BORDER, width=2)
    d.text((100, 610), "Complete Industry-Grade Deliverables", font=F_H2, fill=NAVY)
    delivs = [
        "• FastAPI Backend + 6-Page React TypeScript Dashboard (live CSV upload, outlier toggle, 7x24 heatmap, post formula inspector)",
        "• Project Report in .PDF & .DOCX with Synopsis, SRS, Data Dictionary, ER Diagram, Charts & SQL Reference",
        "• 5-Sheet Excel Workbook (10-post live formulas, KPIs, content ranking, posting slots, data quality audit)",
        "• Power BI Export CSV + DAX Measures + Jupyter Notebook (.ipynb) + Standalone Pipeline Script",
    ]
    cy = 674
    for dv in delivs:
        d.text((100, cy), dv, font=F_BODY, fill=TEXT_DARK)
        cy += 66
    p8 = out_dir / "slide_08.png"
    img.save(p8)
    slides_spec.append((
        p8,
        "Finally, all five automated Pytest suites pass, verifying our cleaning logic, 10-post audit, API routes, and star-schema integrity. "
        "The full-stack FastAPI and React application is live on Railway, with all source code on GitHub and portal deliverables ready in PDF, Word, Excel, and CSV formats. Thank you for watching."
    ))

    return slides_spec


def generate_tts_wavs(slides_spec: list[tuple[Path, str]], out_dir: Path) -> list[tuple[Path, Path, float]]:
    ps_lines = ["Add-Type -AssemblyName System.Speech"]
    ps_lines.append("$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer")
    ps_lines.append("$synth.Rate = 0")
    results: list[tuple[Path, Path]] = []

    for idx, (img_path, text) in enumerate(slides_spec, start=1):
        wav_path = out_dir / f"narration_{idx:02d}.wav"
        escaped = text.replace("'", "''")
        ps_lines.append(f"$synth.SetOutputToWaveFile('{str(wav_path)}')")
        ps_lines.append(f"$synth.Speak('{escaped}')")
        ps_lines.append("$synth.SetOutputToNull()")
        results.append((img_path, wav_path))

    ps_script = out_dir / "tts.ps1"
    ps_script.write_text("\n".join(ps_lines), encoding="utf-8")
    subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps_script)],
        check=True,
    )

    timed: list[tuple[Path, Path, float]] = []
    for img_path, wav_path in results:
        with wave.open(str(wav_path), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            dur = (frames / float(rate)) + 0.8  # slight pause after narration
        timed.append((img_path, wav_path, round(dur, 2)))
    return timed


def render_mp4(timed: list[tuple[Path, Path, float]], out_mp4: Path, tmp_dir: Path) -> None:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    segments: list[Path] = []

    for idx, (img_path, wav_path, dur) in enumerate(timed, start=1):
        seg = tmp_dir / f"seg_{idx:02d}.mp4"
        fade_out_start = max(0.5, dur - 0.35)
        cmd = [
            ffmpeg, "-y",
            "-loop", "1", "-t", f"{dur:.2f}", "-i", str(img_path),
            "-i", str(wav_path),
            "-vf", f"scale=1920:1080,fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_start:.2f}:d=0.35,format=yuv420p",
            "-c:v", "libx264", "-r", "24", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "1",
            "-af", "apad", "-shortest",
            str(seg),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        segments.append(seg)

    concat_txt = tmp_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{s.as_posix()}'" for s in segments), encoding="utf-8")

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy", "-movflags", "+faststart", str(out_mp4),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main() -> None:
    if SCRATCH_DIR.exists():
        shutil.rmtree(SCRATCH_DIR)
    SCRATCH_DIR.mkdir(parents=True, exist_ok=True)

    slides_spec = render_slides(SCRATCH_DIR)
    timed = generate_tts_wavs(slides_spec, SCRATCH_DIR)
    render_mp4(timed, OUT_MP4, SCRATCH_DIR)

    total_sec = sum(d for _, _, d in timed)
    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    shutil.rmtree(SCRATCH_DIR, ignore_errors=True)

    print(f"Created MP4 demo video: {OUT_MP4}")
    print(f"Duration: {total_sec:.1f}s ({total_sec/60:.2f} min) | Size: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
