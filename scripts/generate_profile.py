#!/usr/bin/env python3
"""
Generate minimal, GitHub-native dual-theme animated SVG assets for Rythamo8055.

Assets produced (6 SVGs total):
  - cards/banner-{dark,light}.svg   : Real Rythamo >_ STUDIO V2 lockup with animated wavy rhythm line
  - cards/neofetch-{dark,light}.svg : Minimal dotted-leader neofetch stats card (Andrew6rant x AviVashishta29)
  - cards/activity-{dark,light}.svg : Animated 53-week contribution calendar + 12-month output bars

Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

USERNAME = "Rythamo8055"
REPO_ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = REPO_ROOT / "cards"
LOCKUP_SRC = Path(__file__).resolve().parent / "lockup_v2_source.svg"

# Seamless GitHub-native neutrals + surgical Rythamo Studio accents (#2329A8 / #FF9B29)
THEMES = {
    "dark": {
        "bg": "#0d1117",
        "surface": "#161b22",
        "border": "#21262d",
        "fg": "#e6edf3",
        "muted": "#8b949e",
        "dim": "#6e7681",
        "dots": "#30363d",
        "ink_lockup": "#f2e7e1",   # Khadi cotton lockup ink on dark
        "wave": "#6b73e8",         # Accessible Royal Indigo wavy rhythm line
        "accent": "#ff9b29",       # Surgical Saffron (cli chevron, peak, highlights)
        "key": "#7c84ff",          # Accessible Indigo for neofetch keys
        "empty": "#161b22",
        "h1": "#1f2937",
        "h2": "#2c3468",
        "h3": "#4752b8",
        "h4": "#ff9b29",
        "bar": "#262c36",
        "bar_peak": "#ff9b29",
    },
    "light": {
        "bg": "#ffffff",
        "surface": "#f6f8fa",
        "border": "#e1e4e8",
        "fg": "#1f2328",
        "muted": "#59636e",
        "dim": "#818b98",
        "dots": "#d0d7de",
        "ink_lockup": "#2329a8",   # Canonical Royal Indigo lockup ink on light
        "wave": "#ff9b29",         # Saffron wavy rhythm line
        "accent": "#2329a8",       # Canonical Royal Indigo
        "key": "#2329a8",          # Royal Indigo for neofetch keys
        "empty": "#f0f2f5",
        "h1": "#dce1f7",
        "h2": "#9aa4e5",
        "h3": "#4e59c4",
        "h4": "#2329a8",
        "bar": "#e8ecef",
        "bar_peak": "#2329a8",
    },
}

FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Source Code Pro', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def fetch_json(url: str, token: str | None = None, payload: dict | None = None) -> dict:
    headers = {
        "User-Agent": f"{USERNAME}-profile-generator",
        "Accept": "application/vnd.github+json",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_live_data(token: str) -> tuple[dict, list[dict]]:
    query = """
    query($login: String!) {
      user(login: $login) {
        name
        login
        followers { totalCount }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          totalRepositoryContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                color
              }
            }
          }
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
          totalCount
          nodes {
            name
            description
            url
            pushedAt
            stargazerCount
            forkCount
            primaryLanguage { name }
          }
        }
      }
    }
    """
    gql = fetch_json(
        "https://api.github.com/graphql",
        token=token,
        payload={"query": query, "variables": {"login": USERNAME}},
    )
    repos = gql["data"]["user"]["repositories"]["nodes"]
    return gql, repos


def compute_streaks(days: list[dict]) -> tuple[int, int]:
    longest = 0
    running = 0
    for d in days:
        if d["contributionCount"] > 0:
            running += 1
            if running > longest:
                longest = running
        else:
            running = 0
    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current += 1
        idx -= 1
    return longest, current


def compute_monthly(days: list[dict]) -> list[tuple[str, int]]:
    buckets: dict[str, int] = defaultdict(int)
    for d in days:
        buckets[d["date"][:7]] += d["contributionCount"]
    ordered = sorted(buckets.items())[-12:]
    return [(dt.datetime.strptime(ym, "%Y-%m").strftime("%b").upper(), total) for ym, total in ordered]


def extract_stats(gql: dict, repos_override: list[dict] | None = None) -> dict:
    user = gql["data"]["user"]
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    weeks = cal["weeks"]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    longest_streak, current_streak = compute_streaks(all_days)
    monthly = compute_monthly(all_days)

    repos = repos_override if repos_override is not None else user["repositories"]["nodes"]
    lang_counts: Counter[str] = Counter()
    total_stars = 0
    for r in repos:
        total_stars += r.get("stargazerCount", r.get("stargazers_count", 0))
        pl = r.get("primaryLanguage")
        lang = pl.get("name") if isinstance(pl, dict) else r.get("language")
        if lang:
            lang_counts[lang] += 1

    recent_repo = {"name": "rythamo-studio", "pushed_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")}
    skip = {USERNAME.lower()}
    for r in repos:
        rname = r.get("name", "")
        if rname.lower() in skip or r.get("fork"):
            continue
        recent_repo = {
            "name": rname,
            "pushed_at": (r.get("pushedAt") or r.get("pushed_at") or "")[:10],
        }
        break

    return {
        "login": user.get("login", USERNAME),
        "repos": user["repositories"]["totalCount"],
        "stars": total_stars,
        "total_contributions": cal["totalContributions"],
        "commits": contrib["totalCommitContributions"],
        "prs": contrib["totalPullRequestContributions"],
        "longest_streak": longest_streak,
        "current_streak": current_streak,
        "top_langs": [name for name, _ in lang_counts.most_common(4)] or ["TypeScript", "Python", "C", "Dart"],
        "weeks": weeks,
        "monthly": monthly,
        "recent_repo": recent_repo,
        "updated_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }


def reduced_motion_css() -> str:
    return (
        "@media (prefers-reduced-motion: reduce) { "
        "*, *::before, *::after { animation: none !important; opacity: 1 !important; stroke-dashoffset: 0 !important; transform: none !important; } "
        "}"
    )


def render_banner(theme_name: str) -> str:
    """Real official Rythamo >_ STUDIO V2 lockup with animated squiggly/wavy rhythm line."""
    t = THEMES[theme_name]
    raw = LOCKUP_SRC.read_text(encoding="utf-8")
    # Strip outer <svg ...> and </svg>
    inner = re.sub(r"^<svg[^>]*>", "", raw.strip(), count=1)
    inner = re.sub(r"</svg>\s*$", "", inner.strip(), count=1)

    # Recolor base white ink to theme lockup ink
    inner = inner.replace('fill="#FFFFFF"', f'fill="{t["ink_lockup"]}"')
    inner = inner.replace('stroke="#FFFFFF"', f'stroke="{t["ink_lockup"]}"')

    # Accent the squiggly wavy line (#wavy-track) and animate it drawing on
    chevron_col = "#ff9b29"
    inner = re.sub(
        r'(<path id="wavy-track"[^>]*?)stroke="[^"]*"',
        rf'\1class="wave" pathLength="1000" stroke="{t["wave"]}"',
        inner,
    )
    inner = re.sub(
        r'(<path id="cli-chevron"[^>]*?)stroke="[^"]*"',
        rf'\1stroke="{chevron_col}"',
        inner,
    )
    inner = re.sub(
        r'(<path id="cli-cursor"[^>]*?)stroke="[^"]*"',
        rf'\1class="cursor" stroke="{chevron_col}"',
        inner,
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 250" width="880" height="250" role="img" aria-label="Rythamo Studio — Software and App Engineering">
  <style>
    .wave {{
      stroke-dasharray: 1000;
      stroke-dashoffset: 1000;
      animation: drawWave 1.15s cubic-bezier(0.22, 1, 0.36, 1) 0.12s forwards;
    }}
    .cursor {{
      animation: blink 1.2s steps(1) infinite;
    }}
    @keyframes drawWave {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes blink {{
      0%, 55% {{ opacity: 1; }}
      56%, 100% {{ opacity: 0.15; }}
    }}
    {reduced_motion_css()}
  </style>
  <rect width="880" height="250" fill="{t['bg']}" />
  <g transform="translate(36, -6) scale(0.94)">
    {inner}
  </g>
</svg>
"""


def dot_leader(key: str, val: str, total_chars: int = 44) -> str:
    pad = max(2, total_chars - len(key) - len(val))
    return " " + ("." * pad) + " "


def render_neofetch(theme_name: str, stats: dict) -> str:
    """Minimal Andrew6rant-inspired dotted-leader neofetch with Avi-style line reveal."""
    t = THEMES[theme_name]
    w, h = 880, 198
    langs = ", ".join(stats["top_langs"][:4])
    recent = stats["recent_repo"]

    left_rows = [
        ("Studio", "Rythamo Studio (rythamo.com)"),
        ("Focus", "Agent security, LLM cost cuts"),
        ("Stack", langs),
        ("Apps", "Think Tank, Rythamo Day, Zyro"),
        ("Latest", f"{recent['name']} ({recent['pushed_at']})"),
    ]
    right_rows = [
        ("Repos", f"{stats['repos']} public"),
        ("Contribs", f"{stats['total_contributions']} (12m)"),
        ("Commits", str(stats["commits"])),
        ("PRs", str(stats["prs"])),
        ("Streak", f"{stats['longest_streak']}d max / {stats['current_streak']}d active"),
    ]

    lines_svg = []
    css_rules = []

    def emit_col(rows: list[tuple[str, str]], x: int, col_w: int, prefix: str, accent_keys: set[str]) -> None:
        y0 = 66
        step = 24
        for i, (k, v) in enumerate(rows):
            y = y0 + i * step
            delay = f"{0.06 + i * 0.065:.3f}s"
            cls = f"{prefix}{i}"
            css_rules.append(f".{cls} {{ animation: rowIn 0.34s ease-out {delay} forwards; }}")
            val_col = t["accent"] if k in accent_keys else t["fg"]
            val_w = "600" if k in accent_keys else "400"
            right_x = x + 388
            # Clean dot leader that never touches long keys or long values
            dot_start = x + 64
            dot_end = right_x - (len(v) * 7.2) - 10
            num_dots = max(2, int((dot_end - dot_start) / 6.7))
            dots = "." * num_dots
            lines_svg.append(
                f'<g class="nf {cls}">'
                f'<text x="{x}" y="{y}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600" fill="{t["key"]}">{esc(k)}</text>'
                f'<text x="{dot_start}" y="{y}" font-family="{FONT_MONO}" font-size="11" fill="{t["dots"]}">{dots}</text>'
                f'<text x="{right_x}" y="{y}" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" font-weight="{val_w}" fill="{val_col}">{esc(v)}</text>'
                f'</g>'
            )

    emit_col(left_rows, x=28, col_w=52, prefix="l", accent_keys={"Latest"})
    emit_col(right_rows, x=468, col_w=52, prefix="r", accent_keys={"Contribs", "Streak"})

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="vishnu@rythamo.com profile stats">
  <style>
    .nf {{ opacity: 0; }}
    @keyframes rowIn {{
      from {{ opacity: 0; transform: translateX(-4px); }}
      to {{ opacity: 1; transform: translateX(0); }}
    }}
    {" ".join(css_rules)}
    {reduced_motion_css()}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <text x="28" y="32" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t['fg']}">vishnu<tspan fill="{t['accent']}">@</tspan>rythamo.com</text>
  <line x1="168" y1="28" x2="416" y2="28" stroke="{t['border']}" stroke-width="1" />
  <text x="468" y="32" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t['fg']}">github.stats</text>
  <line x1="566" y1="28" x2="852" y2="28" stroke="{t['border']}" stroke-width="1" />
  <line x1="440" y1="20" x2="440" y2="{h - 20}" stroke="{t['border']}" stroke-width="1" />
  {"".join(lines_svg)}
</svg>
"""


def bucket_level(count: int) -> int:
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 5:
        return 2
    if count <= 9:
        return 3
    return 4


def render_activity(theme_name: str, stats: dict) -> str:
    """AviVashishta29-inspired animated 53-week contribution calendar + 12-month bars."""
    t = THEMES[theme_name]
    w, h = 880, 290
    weeks = stats["weeks"][-53:]
    palette = [t["empty"], t["h1"], t["h2"], t["h3"], t["h4"]]

    cell = 12.6
    gap = 3.2
    pitch = cell + gap
    grid_w = len(weeks) * pitch - gap
    origin_x = (w - grid_w) / 2
    origin_y = 44

    rects = []
    month_labels = []
    last_month = ""
    last_month_wi = -10
    for wi, week in enumerate(weeks):
        x = origin_x + wi * pitch
        days = week["contributionDays"]
        if days:
            m = dt.datetime.strptime(days[0]["date"], "%Y-%m-%d").strftime("%b").upper()
            if m != last_month and wi < len(weeks) - 2 and (wi - last_month_wi) >= 3:
                month_labels.append(
                    f'<text x="{x:.1f}" y="{origin_y - 9}" font-family="{FONT_MONO}" '
                    f'font-size="8.6" font-weight="500" fill="{t["dim"]}" letter-spacing="0.06em">{m}</text>'
                )
                last_month = m
                last_month_wi = wi
        for di, day in enumerate(days):
            y = origin_y + di * pitch
            fill = palette[bucket_level(day["contributionCount"])]
            wave = min(18, int((wi + di * 0.6) / 3.4))
            rects.append(
                f'<rect class="c d{wave}" x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                f'rx="2.5" fill="{fill}"><title>{esc(day["date"])}: {day["contributionCount"]} contributions</title></rect>'
            )

    monthly = stats["monthly"]
    max_val = max((v for _, v in monthly), default=1) or 1
    peak_idx = max(range(len(monthly)), key=lambda i: monthly[i][1]) if monthly else 0
    chart_x = origin_x
    chart_w = grid_w
    base_y = 258
    max_bar_h = 54
    slot = chart_w / max(len(monthly), 1)
    bar_w = min(44.0, slot * 0.60)

    bars = []
    bar_css = []
    for i, (label, val) in enumerate(monthly):
        is_peak = i == peak_idx and val > 0
        bh = max(3.0, (val / max_val) * max_bar_h) if val > 0 else 2.0
        bx = chart_x + i * slot + (slot - bar_w) / 2
        by = base_y - bh
        fill = t["bar_peak"] if is_peak else t["bar"]
        val_col = t["accent"] if is_peak else t["dim"]
        bar_css.append(
            f".b{i} {{ transform-origin: {bx + bar_w / 2:.1f}px {base_y}px; "
            f"animation: grow 0.45s cubic-bezier(0.22, 1, 0.36, 1) {i * 0.04:.3f}s forwards; }}"
        )
        bars.append(
            f'<g class="bar b{i}">'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2.5" fill="{fill}"/>'
            f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="8.8" font-weight="{"700" if is_peak else "500"}" fill="{val_col}">{val}</text>'
            f'</g>'
            f'<text x="{bx + bar_w / 2:.1f}" y="{base_y + 15}" text-anchor="middle" font-family="{FONT_MONO}" '
            f'font-size="8.5" font-weight="{"700" if is_peak else "500"}" fill="{t["fg"] if is_peak else t["dim"]}">{label}</text>'
        )

    css_delays = " ".join(f".d{i} {{ animation-delay: {i * 0.028:.3f}s; }}" for i in range(19))
    peak_label, peak_val = monthly[peak_idx] if monthly else ("—", 0)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="GitHub contribution activity">
  <style>
    .c {{ opacity: 0; animation: pop 0.32s ease-out forwards; }}
    .bar {{ transform: scaleY(0); opacity: 0; }}
    @keyframes pop {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes grow {{ from {{ transform: scaleY(0); opacity: 0; }} to {{ transform: scaleY(1); opacity: 1; }} }}
    {css_delays}
    {" ".join(bar_css)}
    {reduced_motion_css()}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />
  <text x="{origin_x:.1f}" y="22" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t['fg']}">Contribution activity</text>
  <text x="{origin_x + grid_w:.1f}" y="22" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{t['muted']}">Longest streak <tspan fill="{t['fg']}" font-weight="600">{stats['longest_streak']}d</tspan> · Active <tspan fill="{t['accent']}" font-weight="600">{stats['current_streak']}d</tspan></text>
  {"".join(month_labels)}
  {"".join(rects)}
  <line x1="{origin_x:.1f}" y1="174" x2="{origin_x + grid_w:.1f}" y2="174" stroke="{t['border']}" stroke-width="1" />
  <text x="{origin_x:.1f}" y="192" font-family="{FONT_MONO}" font-size="9.2" fill="{t['dim']}">MONTHLY OUTPUT</text>
  <text x="{origin_x + grid_w:.1f}" y="192" text-anchor="end" font-family="{FONT_MONO}" font-size="9.2" fill="{t['muted']}">Peak <tspan fill="{t['accent']}" font-weight="700">{peak_label} ({peak_val})</tspan> · Updated {esc(stats['updated_at'])}</text>
  <line x1="{origin_x:.1f}" y1="{base_y}" x2="{origin_x + grid_w:.1f}" y2="{base_y}" stroke="{t['border']}" stroke-width="1" />
  {"".join(bars)}
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Rythamo8055 wavy banner, neofetch, and activity SVGs.")
    parser.add_argument("--stats-json", type=Path, help="Saved GraphQL JSON snapshot.")
    parser.add_argument("--repos-json", type=Path, help="Optional REST repos JSON.")
    args = parser.parse_args()

    if args.stats_json:
        gql = json.loads(args.stats_json.read_text(encoding="utf-8"))
        repos_override = json.loads(args.repos_json.read_text(encoding="utf-8")) if args.repos_json else None
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            print("ERROR: set GITHUB_TOKEN or pass --stats-json", file=sys.stderr)
            return 1
        gql, repos_override = fetch_live_data(token)

    stats = extract_stats(gql, repos_override=repos_override)
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    for old in CARDS_DIR.glob("*.svg"):
        old.unlink()

    for theme_name in ("dark", "light"):
        (CARDS_DIR / f"banner-{theme_name}.svg").write_text(render_banner(theme_name), encoding="utf-8")
        (CARDS_DIR / f"neofetch-{theme_name}.svg").write_text(render_neofetch(theme_name, stats), encoding="utf-8")
        (CARDS_DIR / f"activity-{theme_name}.svg").write_text(render_activity(theme_name, stats), encoding="utf-8")

    print(f"Generated {len(list(CARDS_DIR.glob('*.svg')))} SVGs in {CARDS_DIR}")
    print(
        f"Stats: {stats['repos']} repos · {stats['total_contributions']} contribs · "
        f"{stats['commits']} commits · {stats['prs']} PRs · latest={stats['recent_repo']['name']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
