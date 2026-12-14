"""Deterministic Dataset Generator for Social Media Engagement Analysis (Project 24).

Generates:
  1. data/raw/social_media_posts_raw.csv (~2,540 rows with realistic patterns
     and injected data-quality test cases: zero views, deleted posts, viral
     outliers, exact duplicates, duplicate post IDs, missing values, negative
     metrics, invalid timestamps, and inconsistent text casing).
  2. data/verification_10_posts.csv (10 reference posts with expected
     hand-computed total engagements and engagement rates for audit checks).

Run from project root:
    python data/prepare_dataset.py
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42

PLATFORMS = [
    ("YouTube", 0.45),
    ("Instagram", 0.28),
    ("X (Twitter)", 0.16),
    ("LinkedIn", 0.11),
]

CONTENT_TYPES = [
    ("Short-Form Video", 0.28, 6.8, 18500),
    ("Tutorial / How-To", 0.20, 5.4, 14200),
    ("Live Stream", 0.14, 4.9, 26000),
    ("Podcast / Interview", 0.14, 3.8, 11500),
    ("Carousel / Infographic", 0.14, 4.3, 9800),
    ("Community Poll / Text", 0.10, 2.7, 6400),
]

CATEGORIES = [
    "Cricket & Sports Highlights",
    "Gaming & Esports",
    "Music & Live Concerts",
    "Cinema & Web Series",
    "Fitness & Athletics",
    "Tech & Creator Gear",
]

CHANNELS = [
    "SportsPulse India",
    "Arena Highlights HQ",
    "Beats & Backstage",
    "CinemaScope Daily",
    "ProEsports Network",
    "FitTrack Studio",
    "CreatorLab Media",
    "MatchDay Breakdown",
]

TITLE_TEMPLATES = {
    "Short-Form Video": [
        "60-Sec Match Turning Point Breakdown",
        "Insane Last-Over Finish Highlights",
        "Quick Studio Mic Comparison in 45s",
        "Behind the Scenes Concert Soundcheck",
        "Top 3 Speed Drills for Athletes",
    ],
    "Tutorial / How-To": [
        "Complete Guide to Color Grading Sports Reels",
        "How to Edit Fast-Paced Gaming Montages",
        "Step-by-Step Home Podcast Audio Setup",
        "Mastering Cricket Swing Mechanics",
        "Thumbnail Psychology That Doubles CTR",
    ],
    "Live Stream": [
        "LIVE Watchalong: Super Over Thriller",
        "Esports Finals Pre-Show Q&A Live",
        "Weekend Music Jam & Fan Requests",
        "Live Trailer Reaction & Breakdown",
        "Creator AMA: Growing Past 100K Subs",
    ],
    "Podcast / Interview": [
        "Inside the Locker Room: Coach Interview",
        "Music Producer Talks Viral Hooks",
        "Pro Gamer Routine & Tournament Prep",
        "Filmmaker Roundtable: Indie Cinema 2026",
        "Sports Nutrition Myths Debunked",
    ],
    "Carousel / Infographic": [
        "2026 Tournament Stats Visualized",
        "5 Camera Angles Every Creator Needs",
        "Album Chart Milestones This Week",
        "Player Form Comparison Chart",
        "Best Posting Times Data Cheat Sheet",
    ],
    "Community Poll / Text": [
        "Vote: Player of the Match Tonight?",
        "Which Soundtrack Deserves Best Score?",
        "Poll: Next Tutorial Topic You Want",
        "Weekend Match Prediction Thread",
        "Quick Tip: Consistency Over Gear",
    ],
}

# Day-of-week engagement multipliers (0=Mon .. 6=Sun) -> Peak on Fri (4) & Sat (5)
DAY_MULTIPLIER = {
    0: 0.86,  # Monday
    1: 0.91,  # Tuesday
    2: 0.96,  # Wednesday
    3: 1.03,  # Thursday
    4: 1.24,  # Friday
    5: 1.32,  # Saturday (Best Day)
    6: 1.14,  # Sunday
}

# Hour-of-day multiplier -> Peak at 19:00-20:00 IST
HOUR_MULTIPLIER = {
    0: 0.58, 1: 0.48, 2: 0.42, 3: 0.40, 4: 0.44, 5: 0.52,
    6: 0.68, 7: 0.78, 8: 0.88, 9: 0.95, 10: 0.98, 11: 1.00,
    12: 1.08, 13: 1.04, 14: 0.96, 15: 0.94, 16: 1.02, 17: 1.15,
    18: 1.28, 19: 1.46, 20: 1.39, 21: 1.26, 22: 1.06, 23: 0.82,
}


def generate_dataset(n_base: int = 2450, seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    rng = np.random.default_rng(seed)
    start_dt = datetime(2025, 7, 1, 0, 0, 0)
    end_dt = datetime(2026, 6, 30, 23, 59, 0)
    total_minutes = int((end_dt - start_dt).total_seconds() // 60)

    platform_names = [p[0] for p in PLATFORMS]
    platform_probs = [p[1] for p in PLATFORMS]

    ct_names = [c[0] for c in CONTENT_TYPES]
    ct_probs = [c[1] for c in CONTENT_TYPES]
    ct_base_er = {c[0]: c[2] for c in CONTENT_TYPES}
    ct_base_views = {c[0]: c[3] for c in CONTENT_TYPES}

    rows: list[dict] = []

    for i in range(1, n_base + 1):
        post_id = f"POST-{i:05d}"
        platform = str(rng.choice(platform_names, p=platform_probs))
        content_type = str(rng.choice(ct_names, p=ct_probs))
        category = str(rng.choice(CATEGORIES))
        channel = str(rng.choice(CHANNELS))
        title = f"{rng.choice(TITLE_TEMPLATES[content_type])} #{100 + (i % 900)}"

        rand_min = int(rng.integers(0, total_minutes))
        pub_dt = start_dt + timedelta(minutes=rand_min)
        dow = pub_dt.weekday()
        hour = pub_dt.hour

        plat_boost = {"YouTube": 1.18, "Instagram": 1.05, "X (Twitter)": 0.82, "LinkedIn": 0.76}[platform]
        er_mult = DAY_MULTIPLIER[dow] * HOUR_MULTIPLIER[hour]

        raw_views = ct_base_views[content_type] * plat_boost * rng.lognormal(mean=-0.15, sigma=0.65)
        views = max(120, int(round(raw_views)))
        reach = int(round(views * rng.uniform(1.04, 1.38)))

        base_er_pct = ct_base_er[content_type] * er_mult * rng.uniform(0.68, 1.38)
        base_er_pct = float(np.clip(base_er_pct, 0.35, 16.5))

        total_eng = max(1, int(round(views * (base_er_pct / 100.0))))
        like_share = rng.uniform(0.66, 0.78)
        comment_share = rng.uniform(0.11, 0.21)
        likes = int(round(total_eng * like_share))
        comments = int(round(total_eng * comment_share))
        shares = max(0, total_eng - likes - comments)

        duration_sec = int(
            {
                "Short-Form Video": rng.integers(18, 60),
                "Tutorial / How-To": rng.integers(360, 1400),
                "Live Stream": rng.integers(1800, 7200),
                "Podcast / Interview": rng.integers(1500, 4800),
                "Carousel / Infographic": 0,
                "Community Poll / Text": 0,
            }[content_type]
        )

        rows.append(
            {
                "post_id": post_id,
                "platform": platform,
                "channel_name": channel,
                "content_type": content_type,
                "category": category,
                "title": title,
                "published_at": pub_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "views": views,
                "reach": reach,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "status": "Published",
                "duration_seconds": duration_sec,
            }
        )

    df = pd.DataFrame(rows)

    # ------------------------------------------------------------------
    # Inject Required Key Test Cases (Project 24 Column F & P4)
    # ------------------------------------------------------------------
    next_id = n_base + 1

    # 1. Zero Views Posts (15 rows: 12 zero-view normal, 3 zero-view with stray interactions)
    zero_view_rows = []
    for z in range(15):
        dt = start_dt + timedelta(days=int(rng.integers(10, 340)), hours=int(rng.integers(0, 24)))
        has_stray = z < 3
        zero_view_rows.append(
            {
                "post_id": f"POST-{next_id:05d}",
                "platform": str(rng.choice(platform_names)),
                "channel_name": str(rng.choice(CHANNELS)),
                "content_type": str(rng.choice(ct_names)),
                "category": str(rng.choice(CATEGORIES)),
                "title": f"Unlisted / Zero-Impression Test Post #{z + 1}",
                "published_at": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "views": 0,
                "reach": 0 if not has_stray else 5,
                "likes": 2 if has_stray else 0,
                "comments": 1 if has_stray else 0,
                "shares": 0,
                "status": "Published",
                "duration_seconds": 45,
            }
        )
        next_id += 1

    # 2. Deleted Posts (28 rows: explicit status='Deleted' or '[deleted]' title)
    deleted_rows = []
    for d in range(28):
        dt = start_dt + timedelta(days=int(rng.integers(5, 350)), hours=int(rng.integers(0, 24)))
        is_status_del = d < 22
        deleted_rows.append(
            {
                "post_id": f"POST-{next_id:05d}",
                "platform": str(rng.choice(platform_names)),
                "channel_name": str(rng.choice(CHANNELS)),
                "content_type": str(rng.choice(ct_names)),
                "category": str(rng.choice(CATEGORIES)),
                "title": "[Deleted Post] Removed by Creator" if not is_status_del else f"Removed Highlight Clip #{d + 1}",
                "published_at": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "views": int(rng.integers(100, 12000)),
                "reach": int(rng.integers(120, 14000)),
                "likes": int(rng.integers(5, 350)),
                "comments": int(rng.integers(0, 45)),
                "shares": int(rng.integers(0, 25)),
                "status": "Deleted" if is_status_del else "Published",
                "duration_seconds": 55,
            }
        )
        next_id += 1

    # 3. Outlier Viral Posts (18 rows: mega-views + super-high engagement rate)
    viral_rows = []
    for v in range(18):
        # Concentrate viral posts on peak evenings (Fri/Sat 19:00-20:00)
        base_day = start_dt + timedelta(days=int(rng.integers(1, 50)) * 7 + int(rng.choice([4, 5])))
        dt = base_day.replace(hour=int(rng.choice([19, 20])), minute=int(rng.integers(0, 60)))
        v_views = int(rng.integers(280000, 1850000))
        v_er = float(rng.uniform(11.5, 24.5))
        tot_e = int(round(v_views * v_er / 100.0))
        v_likes = int(round(tot_e * 0.68))
        v_comments = int(round(tot_e * 0.16))
        v_shares = tot_e - v_likes - v_comments
        ct = "Short-Form Video" if v % 2 == 0 else "Live Stream"
        viral_rows.append(
            {
                "post_id": f"POST-{next_id:05d}",
                "platform": "YouTube" if v % 3 != 0 else "Instagram",
                "channel_name": str(rng.choice(CHANNELS)),
                "content_type": ct,
                "category": "Cricket & Sports Highlights" if v % 2 == 0 else "Music & Live Concerts",
                "title": f"VIRAL Mega-Hit Moment #{v + 1}",
                "published_at": dt.strftime("%Y-%m-%d %H:%M:%S"),
                "views": v_views,
                "reach": int(round(v_views * 1.25)),
                "likes": v_likes,
                "comments": v_comments,
                "shares": v_shares,
                "status": "Published",
                "duration_seconds": 48 if ct == "Short-Form Video" else 2400,
            }
        )
        next_id += 1

    df = pd.concat([df, pd.DataFrame(zero_view_rows + deleted_rows + viral_rows)], ignore_index=True)

    # 4. Inject missing values (NaN) on 24 non-edge rows
    for idx in rng.choice(range(0, n_base), size=24, replace=False):
        col = str(rng.choice(["likes", "comments", "shares", "channel_name", "duration_seconds"]))
        df.loc[idx, col] = np.nan

    # 5. Inject negative / invalid metrics on 10 rows
    for idx in rng.choice(range(0, n_base), size=10, replace=False):
        col = str(rng.choice(["views", "likes", "comments"]))
        df.loc[idx, col] = -int(rng.integers(5, 250))

    # 6. Inject invalid timestamps on 6 rows
    for idx in rng.choice(range(0, n_base), size=6, replace=False):
        df.loc[idx, "published_at"] = "invalid-timestamp"

    # 7. Inject inconsistent text casing on 40 rows
    casing_plat = {"YouTube": "youtube", "Instagram": "IG", "X (Twitter)": "twitter", "LinkedIn": "linkedin"}
    casing_ct = {
        "Short-Form Video": "shorts",
        "Tutorial / How-To": "tutorial",
        "Live Stream": "LIVE",
        "Podcast / Interview": "podcast",
    }
    for idx in rng.choice(range(0, n_base), size=40, replace=False):
        p = df.loc[idx, "platform"]
        if p in casing_plat:
            df.loc[idx, "platform"] = casing_plat[p]
        ct = df.loc[idx, "content_type"]
        if ct in casing_ct:
            df.loc[idx, "content_type"] = casing_ct[ct]

    # 8. Inject 14 exact duplicate rows + 6 duplicate post_id rows
    exact_dups = df.iloc[:14].copy()
    id_dups = df.iloc[20:26].copy()
    id_dups["likes"] = id_dups["likes"].fillna(0) + 15
    df = pd.concat([df, exact_dups, id_dups], ignore_index=True)

    # Shuffle deterministically
    df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)

    # ------------------------------------------------------------------
    # Build 10-Post Manual Verification Dataset (Acceptance Criterion)
    # ------------------------------------------------------------------
    ver_records = [
        ("VER-001", "YouTube", "Short-Form Video", "2026-03-14 19:30:00", 25000, 1600, 240, 160, "Published"),
        ("VER-002", "YouTube", "Tutorial / How-To", "2026-03-13 20:00:00", 18000, 820, 145, 115, "Published"),
        ("VER-003", "Instagram", "Short-Form Video", "2026-03-14 19:15:00", 42000, 2950, 410, 420, "Published"),
        ("VER-004", "Instagram", "Carousel / Infographic", "2026-03-11 18:00:00", 12500, 480, 65, 80, "Published"),
        ("VER-005", "X (Twitter)", "Community Poll / Text", "2026-03-09 12:30:00", 8400, 175, 42, 35, "Published"),
        ("VER-006", "LinkedIn", "Tutorial / How-To", "2026-03-10 10:00:00", 9600, 310, 58, 64, "Published"),
        ("VER-007", "YouTube", "Live Stream", "2026-03-15 20:30:00", 65000, 3100, 680, 250, "Published"),
        ("VER-008", "YouTube", "Podcast / Interview", "2026-03-12 17:00:00", 15000, 420, 95, 55, "Published"),
        ("VER-009", "Instagram", "Short-Form Video", "2026-03-14 20:00:00", 0, 0, 0, 0, "Published"),  # Zero-views edge case
        ("VER-010", "YouTube", "Short-Form Video", "2026-03-14 19:45:00", 850000, 92000, 18500, 25500, "Published"),  # Viral outlier
    ]
    ver_rows = []
    for pid, plat, ct, pub, views, likes, comments, shares, status in ver_records:
        tot = likes + comments + shares
        er = round((tot / views) * 100.0, 4) if views > 0 else 0.0
        ver_rows.append(
            {
                "post_id": pid,
                "platform": plat,
                "content_type": ct,
                "published_at": pub,
                "views": views,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "status": status,
                "expected_total_engagements": tot,
                "expected_engagement_rate_pct": er,
            }
        )
    ver_df = pd.DataFrame(ver_rows)
    return df, ver_df


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare Social Media Engagement dataset.")
    parser.add_argument("--rows", type=int, default=2450, help="Base valid posts count before edge cases.")
    parser.add_argument("--seed", type=int, default=SEED, help="Deterministic random seed.")
    args = parser.parse_args()

    root_dir = Path(__file__).resolve().parent.parent
    raw_dir = root_dir / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    raw_path = raw_dir / "social_media_posts_raw.csv"
    ver_path = root_dir / "data" / "verification_10_posts.csv"

    raw_df, ver_df = generate_dataset(n_base=args.rows, seed=args.seed)
    raw_df.to_csv(raw_path, index=False)
    ver_df.to_csv(ver_path, index=False)

    print(f"Saved raw dataset: {raw_path} ({len(raw_df):,} rows)")
    print(f"Saved 10-post verification sheet: {ver_path} ({len(ver_df)} rows)")


if __name__ == "__main__":
    main()
