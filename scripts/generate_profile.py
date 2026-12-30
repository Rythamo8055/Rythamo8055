#!/usr/bin/env python3
"""
Generate minimal, GitHub-native dual-theme SVG assets for Rythamo8055.

Design system:
  - 90%+ quiet neutral GitHub-native canvas (zero loud full-bleed color slabs)
  - Canonical 05A Ry monogram (from RYTHAMO-AGENT-BRAND-KIT.md)
  - Surgical 5-10% Rythamo Studio accents: Indigo (#2329A8) & Saffron (#FF9B29)
  - Zero external dependencies (Python 3 stdlib only)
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
README_PATH = REPO_ROOT / "README.md"

# Restrained GitHub-native neutrals + surgical Rythamo Studio accents (#2329A8 / #FF9B29)
THEMES = {
    "dark": {
        "bg": "#0d1117",          # Seamless GitHub dark canvas
        "surface": "#161b22",     # Subtle tonal surface
        "border": "#21262d",      # Quiet hairline
        "fg": "#e6edf3",          # Primary ink
        "muted": "#8b949e",       # Secondary ink
        "dim": "#6e7681",         # Axis & caption ink
        "mono": "#f2e7e1",        # Canonical Khadi cotton ink for 05A Ry mark
        "accent": "#ff9b29",      # Surgical Saffron (5% max)
        "accent2": "#6b73e8",     # Soft indigo tint readable on #0d1117
        "empty": "#161b22",
        "h1": "#1f2937",
        "h2": "#2c3468",
        "h3": "#4752b8",
        "h4": "#ff9b29",
        "bar": "#262c36",
        "bar_peak": "#ff9b29",
    },
    "light": {
        "bg": "#ffffff",          # Seamless GitHub light canvas
        "surface": "#f6f8fa",     # Subtle tonal surface
        "border": "#e1e4e8",      # Quiet hairline
        "fg": "#1f2328",          # Primary ink
        "muted": "#59636e",       # Secondary ink
        "dim": "#818b98",         # Axis & caption ink
        "mono": "#2329a8",        # Canonical Royal Indigo for 05A Ry mark
        "accent": "#2329a8",      # Surgical Royal Indigo
        "accent2": "#d97706",     # Deep warm saffron readable on white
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

# Canonical 05A Ry monogram (viewBox="0 0 440 440") from RYTHAMO-AGENT-BRAND-KIT.md
RY_MONOGRAM_PATHS = [
    "M160.2 59.8L160.2 262.3L160.8 269.2L162.5 271.3L165.7 272.4L174.2 272.8L182.8 272.4L186 271.3L187.7 269.2L188.3 263.7L188.3 61.3L187.7 54.3L186 52.2L182.8 51.1L174.2 50.7L165.7 51.1L162.5 52.2L160.8 54.3Z",
    "M82.7 72.8L268.2 73.7L275.9 74.8L279.9 75.9L283.3 77.2L288.8 80.6L291 82.5L293.6 85.3L295.6 88.5L296.9 91L298.8 96.7L299.7 104L299.4 110.5L297.8 118L295.1 124.9L292.8 128.6L287.7 134L279.9 140L270.2 145.5L258.8 150.5L246.1 154.9L232.4 158.7L217.8 161.8L196.1 165.3L176.4 167.4L171.9 168.2L168.9 169.8L166.4 172.1L164.6 174.9L163.5 178.1L163.4 181.5L164.1 184.8L165.6 187.9L167.9 190.4L170.8 192.2L174 193.3L177.4 193.4L191.3 192.2L214.5 189.2L235.1 185.3L252.8 180.9L269.5 175.2L283.1 169.3L288.6 166.4L295.5 162.2L305.1 154.9L309.4 150.9L313.4 146.6L315.8 143.5L319.1 138.1L322.1 131.8L323.9 126.8L325.7 120L326.8 113L327.2 105.8L327.1 100.4L326.2 93.2L324.9 87.8L323.2 82.6L321 77.4L318.2 72.5L314.8 67.7L310.8 63.3L306.3 59.3L301.2 55.8L295.6 52.7L289.6 50.2L283.1 48.3L276.1 47L271.3 46.5L263.7 46.2L84.1 46.8L77.6 47.4L75.7 49L74.6 52L74.3 59.8L74.6 67.7L75.7 70.7L77.6 72.3Z",
    "M175.8 193.5L188 194.2L201.8 195.9L213.1 197.9L225.5 201.1L235.3 204.4L244.2 208.4L252.2 213L259.1 218.1L263.2 221.9L266.7 225.9L269.9 230.3L272.5 234.9L289.6 277.2L300 299.3L301.6 302L303.9 304.2L306.6 305.7L309.6 306.5L312.7 306.4L315.7 305.6L318.4 304L320.6 301.7L322.1 299L322.9 296L322.8 292.9L322 289.9L313.6 267.3L298.3 228.9L295.8 223.2L291.7 216.2L287 209.7L281.8 203.7L274.4 197L266.4 191.2L255.9 185.2L244.7 180.2L232.9 176.1L220.6 172.9L207.8 170.5L192.5 168.6L176.9 167.5L173.5 167.8L170.3 168.9L167.5 170.9L165.3 173.5L163.9 176.6L163.3 179.9L163.6 183.3L164.8 186.5L166.7 189.3L169.3 191.4L172.4 192.9Z",
    "M350.1 149.2L326.6 222.3L316.2 252.7L308.3 273.9L300.1 294.9L291.4 315.1L282.3 334.4L274.1 349.9L268.5 357.2L262.7 363L255.9 367.7L250 370.4L245.8 371.5L241.7 372.1L236.9 372L233 371.4L229.2 370.2L225.6 368.5L215.9 361.7L213.5 361.6L210.9 363.1L205.6 368.5L200.8 374.4L199.7 377.2L200.1 379.6L203.4 383.2L206.8 386.2L211.8 389.6L215.7 391.8L223.9 395.3L231.2 397.1L238.6 397.8L246.1 397.6L253.7 396.3L261.1 394L267 391.5L274 387.4L280.8 382.3L285.9 377.6L291.9 370.8L296.3 364.7L299.1 360.3L304.9 349.3L314.7 329.2L324 308.3L332.7 286.9L343.2 259L351.9 234.3L376.9 157.7L378 152.3L377 149.8L374.3 147.7L366.3 144.8L358.1 142.5L354.7 142.6L352.4 144.1Z",
]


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

    recent_repo = None
    skip = {USERNAME.lower()}
    for r in repos:
        rname = r.get("name", "")
        if rname.lower() in skip or r.get("fork"):
            continue
        recent_repo = {
            "name": rname,
            "description": (r.get("description") or "").strip(),
            "url": r.get("url") or r.get("html_url") or f"https://github.com/{USERNAME}/{rname}",
            "pushed_at": (r.get("pushedAt") or r.get("pushed_at") or "")[:10],
            "language": (
                r.get("primaryLanguage", {}).get("name")
                if isinstance(r.get("primaryLanguage"), dict)
                else r.get("language")
            )
            or "",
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
        "*, *::before, *::after { animation: none !important; opacity: 1 !important; transform: none !important; } "
        "}"
    )


def render_hero(theme_name: str, stats: dict) -> str:
    """Quiet, GitHub-native editorial hero with the real 05A Ry monogram."""
    t = THEMES[theme_name]
    w, h = 880, 148
    monogram_paths = []
    for i, d in enumerate(RY_MONOGRAM_PATHS):
        delay = f"{i * 0.1:.2f}s"
        monogram_paths.append(
            f'<path class="mp" d="{d}" fill="{t["mono"]}" style="animation-delay:{delay}" />'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Vishnu Vardhan M — Rythamo Studio, Software and App Engineering">
  <style>
    .mp {{ opacity: 0; animation: fadeIn 0.42s ease-out forwards; }}
    .tx {{ opacity: 0; animation: fadeIn 0.45s ease-out 0.16s forwards; }}
    @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    {reduced_motion_css()}
  </style>

  <rect width="{w}" height="{h}" fill="{t['bg']}" />

  <!-- Canonical 05A Ry monogram inside subtle neutral frame -->
  <rect x="0.5" y="14" width="112" height="112" rx="18" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <g transform="translate(8, 22) scale(0.22)">
    {"".join(monogram_paths)}
  </g>

  <!-- Primary editorial identity -->
  <g transform="translate(142, 0)">
    <g class="tx">
      <text x="0" y="54" font-family="{FONT_SANS}" font-size="30" font-weight="700" letter-spacing="-0.025em" fill="{t['fg']}">Vishnu Vardhan M</text>
      <text x="0" y="81" font-family="{FONT_SANS}" font-size="14.5" font-weight="400" fill="{t['muted']}">Founder, Rythamo Studio: Software &amp; App Engineering</text>
      <text x="0" y="108" font-family="{FONT_MONO}" font-size="11.5" font-weight="500" fill="{t['dim']}">Software in rhythm with your customers · <tspan fill="{t['accent']}">rythamo.com</tspan></text>
    </g>
  </g>

  <!-- Quiet right-aligned telemetry -->
  <g transform="translate(876, 0)">
    <g class="tx">
      <text x="0" y="52" text-anchor="end" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="{t['fg']}">{stats['total_contributions']} <tspan font-weight="400" fill="{t['dim']}">contribs / yr</tspan></text>
      <text x="0" y="76" text-anchor="end" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="{t['fg']}">{stats['repos']} <tspan font-weight="400" fill="{t['dim']}">public repos</tspan></text>
      <text x="0" y="100" text-anchor="end" font-family="{FONT_MONO}" font-size="12" font-weight="600" fill="{t['fg']}">{stats['commits']} <tspan font-weight="400" fill="{t['dim']}">commits ·</tspan> {stats['prs']} <tspan font-weight="400" fill="{t['dim']}">PRs</tspan></text>
    </g>
  </g>

  <line x1="0" y1="{h - 1}" x2="{w}" y2="{h - 1}" stroke="{t['border']}" stroke-width="1" />
</svg>
"""
    return svg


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
    """Combined minimal activity graphic: 53-week heatmap + 12-month bars on GitHub-native ground."""
    t = THEMES[theme_name]
    w, h = 880, 294
    weeks = stats["weeks"][-53:]
    palette = [t["empty"], t["h1"], t["h2"], t["h3"], t["h4"]]

    # Heatmap grid (top)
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

    # Monthly bar strip (bottom)
    monthly = stats["monthly"]
    max_val = max((v for _, v in monthly), default=1) or 1
    peak_idx = max(range(len(monthly)), key=lambda i: monthly[i][1]) if monthly else 0
    chart_x = origin_x
    chart_w = grid_w
    base_y = 262
    max_bar_h = 56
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

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="GitHub contribution activity — {stats['total_contributions']} contributions in the last year">
  <style>
    .c {{ opacity: 0; animation: pop 0.32s ease-out forwards; }}
    .bar {{ transform: scaleY(0); opacity: 0; }}
    @keyframes pop {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes grow {{ from {{ transform: scaleY(0); opacity: 0; }} to {{ transform: scaleY(1); opacity: 1; }} }}
    {css_delays}
    {" ".join(bar_css)}
    {reduced_motion_css()}
  </style>

  <rect width="{w}" height="{h}" rx="10" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />

  <text x="{origin_x:.1f}" y="22" font-family="{FONT_SANS}" font-size="12" font-weight="600" fill="{t['fg']}">Contribution activity</text>
  <text x="{origin_x + grid_w:.1f}" y="22" text-anchor="end" font-family="{FONT_MONO}" font-size="10.2" fill="{t['muted']}">Longest streak <tspan fill="{t['fg']}" font-weight="600">{stats['longest_streak']}d</tspan> · Active <tspan fill="{t['accent']}" font-weight="600">{stats['current_streak']}d</tspan></text>

  {"".join(month_labels)}
  {"".join(rects)}

  <line x1="{origin_x:.1f}" y1="176" x2="{origin_x + grid_w:.1f}" y2="176" stroke="{t['border']}" stroke-width="1" />
  <text x="{origin_x:.1f}" y="194" font-family="{FONT_MONO}" font-size="9.2" fill="{t['dim']}">MONTHLY OUTPUT</text>
  <text x="{origin_x + grid_w:.1f}" y="194" text-anchor="end" font-family="{FONT_MONO}" font-size="9.2" fill="{t['muted']}">Peak <tspan fill="{t['accent']}" font-weight="700">{peak_label} ({peak_val})</tspan> · Updated {esc(stats['updated_at'])}</text>

  <line x1="{origin_x:.1f}" y1="{base_y}" x2="{origin_x + grid_w:.1f}" y2="{base_y}" stroke="{t['border']}" stroke-width="1" />
  {"".join(bars)}
</svg>
"""
    return svg


def update_now_section(stats: dict) -> None:
    if not README_PATH.exists():
        return
    recent = stats.get("recent_repo")
    if not recent:
        return
    lang_tag = f" ({recent['language']})" if recent["language"] else ""
    now_line = (
        f"> **Latest push:** [`{recent['name']}`]({recent['url']}){lang_tag}, {recent['pushed_at']}."
    )
    content = README_PATH.read_text(encoding="utf-8")
    pattern = r"<!-- NOW:START -->.*?<!-- NOW:END -->"
    replacement = f"<!-- NOW:START -->\n{now_line}\n<!-- NOW:END -->"
    if re.search(pattern, content, flags=re.S):
        README_PATH.write_text(re.sub(pattern, replacement, content, flags=re.S), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate minimal GitHub-native Rythamo8055 SVGs.")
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
        (CARDS_DIR / f"hero-{theme_name}.svg").write_text(render_hero(theme_name, stats), encoding="utf-8")
        (CARDS_DIR / f"activity-{theme_name}.svg").write_text(render_activity(theme_name, stats), encoding="utf-8")

    update_now_section(stats)
    print(f"Generated {len(list(CARDS_DIR.glob('*.svg')))} minimal SVGs in {CARDS_DIR}")
    print(
        f"Stats: {stats['repos']} repos · {stats['total_contributions']} contribs · "
        f"{stats['commits']} commits · {stats['prs']} PRs · streak {stats['longest_streak']}d/{stats['current_streak']}d"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
