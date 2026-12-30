#!/usr/bin/env python3
"""
Generate minimal, GitHub-native dual-theme animated SVG assets for Rythamo8055.

Assets produced (6 SVGs total):
  - cards/banner-{dark,light}.svg   : Official Rythamo >_ STUDIO V2 lockup with animated wavy rhythm line
  - cards/neofetch-{dark,light}.svg : Terminal neofetch card (ASCII Ry mark + dotted-leader stats + SMIL count-up)
  - cards/stats-{dark,light}.svg    : AviVashishta29-style 2x3 `$ metric` terminal tile panel with SMIL count-up

No duplicate contribution heatmap (GitHub renders its own real green graph below the README).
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
from collections import Counter
from pathlib import Path

USERNAME = "Rythamo8055"
REPO_ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = REPO_ROOT / "cards"
LOCKUP_SRC = Path(__file__).resolve().parent / "lockup_v2_source.svg"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "surface": "#0d1117",
        "tile": "#161b22",
        "bar_bg": "#161b22",
        "border": "#30363d",
        "fg": "#e6edf3",
        "muted": "#8b949e",
        "dim": "#6e7681",
        "dots": "#30363d",
        "ink_lockup": "#f2e7e1",
        "wave": "#6b73e8",
        "accent": "#ff9b29",
        "key": "#7c84ff",
        "ascii": "#e6edf3",
        "ascii_accent": "#ff9b29",
        "dot_win": "#484f58",
        "swatches": ["#161b22", "#30363d", "#2329a8", "#6b73e8", "#f2e7e1", "#ff9b29"],
    },
    "light": {
        "bg": "#ffffff",
        "surface": "#ffffff",
        "tile": "#f6f8fa",
        "bar_bg": "#f6f8fa",
        "border": "#d0d7de",
        "fg": "#1f2328",
        "muted": "#59636e",
        "dim": "#656d76",
        "dots": "#d0d7de",
        "ink_lockup": "#2329a8",
        "wave": "#ff9b29",
        "accent": "#d97706",
        "key": "#2329a8",
        "ascii": "#1f2328",
        "ascii_accent": "#2329a8",
        "dot_win": "#afb8c1",
        "swatches": ["#f6f8fa", "#d0d7de", "#2329a8", "#6b73e8", "#f2e7e1", "#ff9b29"],
    },
}

FONT_MONO = "'JetBrains Mono', 'Source Code Pro', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Clean compact ASCII Ry mark (prints row-by-row in the terminal panel)
ASCII_RY = [
    "  ▄▄████████▄▄        ",
    "  █████████████▄      ",
    "  ███        ▀███     ",
    "  ███         ███     ",
    "  ███       ▄███▀     ",
    "  ████████████▀       ",
    "  ███   ▀███▄         ",
    "  ███     ▀███▄   ██  ",
    "  ███       ▀███▄ ██  ",
    "  ███         ▀█████  ",
    "               ▄███▀  ",
    "           ▄▄████▀    ",
    "           ▀▀▀        ",
]


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def short_date(iso: str) -> str:
    if not iso:
        return "-"
    d = dt.date.fromisoformat(iso[:10])
    return d.strftime("%b ") + str(d.day)


def fmt_num(v: float | int, like: float | int) -> str:
    if isinstance(like, float):
        return f"{v:,.1f}"
    return f"{int(round(v)):,}"


def smil_count_up(
    value: float | int,
    x: float,
    y: float,
    attrs: str,
    begin: float,
    dur: float = 1.0,
    frames: int = 16,
    suffix: str = "",
    suffix_attrs: str = "",
) -> str:
    """Zero-JS cubic ease-out count-up via pre-rendered SMIL <set> frames."""
    tail = f"<tspan {suffix_attrs}>{esc(suffix)}</tspan>" if suffix else ""
    parts = []
    for k in range(1, frames + 1):
        p = k / frames
        eased = value * (1 - (1 - p) ** 3)
        t_on = begin + dur * (k - 1) / frames
        t_off = begin + dur * k / frames
        anim = f'<set attributeName="opacity" to="1" begin="{t_on:.3f}s"/>'
        if k < frames:
            anim += f'<set attributeName="opacity" to="0" begin="{t_off:.3f}s"/>'
        parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" {attrs} opacity="0">'
            f'{fmt_num(eased, value)}{tail}{anim}</text>'
        )
    return "".join(parts)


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


def compute_streak_details(days: list[dict]) -> tuple[dict, dict, dict, int, float]:
    longest_len = 0
    longest_start = ""
    longest_end = ""
    run_len = 0
    run_start = ""

    active_days = 0
    best_day = {"date": "", "count": 0}

    for d in days:
        c = d["contributionCount"]
        dt_str = d["date"]
        if c > best_day["count"]:
            best_day = {"date": dt_str, "count": c}
        if c > 0:
            active_days += 1
            if run_len == 0:
                run_start = dt_str
            run_len += 1
            if run_len > longest_len:
                longest_len = run_len
                longest_start = run_start
                longest_end = dt_str
        else:
            run_len = 0

    # Current streak (allow today = 0 if day just started)
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    cur_end = days[idx]["date"] if idx >= 0 and days[idx]["contributionCount"] > 0 else ""
    cur_len = 0
    cur_start = ""
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        cur_start = days[idx]["date"]
        cur_len += 1
        idx -= 1

    total = sum(d["contributionCount"] for d in days)
    avg_active = round(total / active_days, 1) if active_days else 0.0

    longest = {"length": longest_len, "start": longest_start, "end": longest_end}
    current = {"length": cur_len, "start": cur_start, "end": cur_end}
    return longest, current, best_day, active_days, avg_active


def extract_stats(gql: dict, repos_override: list[dict] | None = None) -> dict:
    user = gql["data"]["user"]
    contrib = user["contributionsCollection"]
    cal = contrib["contributionCalendar"]
    all_days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    longest, current, best_day, active_days, avg_active = compute_streak_details(all_days)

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
        "longest_streak": longest,
        "current_streak": current,
        "best_day": best_day,
        "active_days": active_days,
        "total_days": len(all_days) or 365,
        "avg_active": avg_active,
        "top_langs": [name for name, _ in lang_counts.most_common(4)] or ["TypeScript", "Python", "C", "Dart"],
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
    """Official Rythamo >_ STUDIO V2 lockup with animated squiggly/wavy rhythm line."""
    t = THEMES[theme_name]
    raw = LOCKUP_SRC.read_text(encoding="utf-8")
    inner = re.sub(r"^<svg[^>]*>", "", raw.strip(), count=1)
    inner = re.sub(r"</svg>\s*$", "", inner.strip(), count=1)

    inner = inner.replace('fill="#FFFFFF"', f'fill="{t["ink_lockup"]}"')
    inner = inner.replace('stroke="#FFFFFF"', f'stroke="{t["ink_lockup"]}"')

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

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 246" width="880" height="246" role="img" aria-label="Rythamo Studio: Software and App Engineering">
  <style>
    .wave {{
      stroke-dasharray: 1000;
      stroke-dashoffset: 1000;
      animation: drawWave 1.15s cubic-bezier(0.22, 1, 0.36, 1) 0.1s forwards;
    }}
    .cursor {{
      animation: blink 1.2s steps(1) infinite;
    }}
    @keyframes drawWave {{ to {{ stroke-dashoffset: 0; }} }}
    @keyframes blink {{
      0%, 55% {{ opacity: 1; }}
      56%, 100% {{ opacity: 0.15; }}
    }}
    {reduced_motion_css()}
  </style>
  <rect width="880" height="246" fill="{t['bg']}" />
  <g transform="translate(36, -6) scale(0.94)">
    {inner}
  </g>
</svg>
"""


def render_neofetch(theme_name: str, stats: dict) -> str:
    """Authentic terminal neofetch card: row-by-row ASCII mark + dotted-leader stats + SMIL count-up."""
    t = THEMES[theme_name]
    w, h = 880, 342
    langs = ", ".join(stats["top_langs"][:4])
    recent = stats["recent_repo"]
    ls = stats["longest_streak"]["length"]
    cs = stats["current_streak"]["length"]

    ascii_svg = []
    css_rules = []
    for i, line in enumerate(ASCII_RY):
        y = 98 + i * 16.5
        delay = f"{i * 0.04:.3f}s"
        cls = f"a{i}"
        css_rules.append(f".{cls} {{ animation: typeRow 0.28s ease-out {delay} forwards; }}")
        ascii_svg.append(
            f'<text class="nf {cls}" x="136" y="{y:.1f}" text-anchor="middle" '
            f'font-family="{FONT_MONO}" font-size="12.2" xml:space="preserve" fill="{t["ascii"]}">{esc(line)}</text>'
        )

    ascii_svg.append(
        f'<text class="nf a13" x="136" y="318" text-anchor="middle" '
        f'font-family="{FONT_MONO}" font-size="10.2" font-weight="600" letter-spacing="0.1em" fill="{t["ascii_accent"]}">&gt;_ RYTHAMO · 8055</text>'
    )
    css_rules.append(".a13 { animation: typeRow 0.35s ease-out 0.56s forwards; }")

    rows = [
        ("header", "vishnu@rythamo.com", "", None),
        ("kv", "Studio", "Rythamo Studio (rythamo.com)", None),
        ("kv", "Role", "Founder &amp; Software Engineer", None),
        ("kv", "Focus", "Agent security, LLM cost cuts, SaaS rescue", None),
        ("kv", "Stack", langs, None),
        ("kv", "Apps", "Think Tank, Rythamo Day, NewsGram, Zyro", None),
        ("kv", "Latest", f"{esc(recent['name'])} ({esc(recent['pushed_at'])})", None),
        ("header", "GitHub Stats", "", None),
        ("kv", "Repos", f"{stats['repos']} public", (stats["repos"], " public")),
        ("kv", "Contribs", f"{stats['total_contributions']} (last 12m)", (stats["total_contributions"], " (last 12m)")),
        ("kv", "Commits", f"{stats['commits']}", (stats["commits"], "")),
        ("kv", "PRs", f"{stats['prs']}", (stats["prs"], "")),
        ("kv", "Streak", f"{ls}d longest / {cs}d active", None),
    ]

    x_left = 292
    x_right = 844
    dot_x = 374
    y = 70
    row_svg = []
    ri = 0
    for kind, k, v, count_spec in rows:
        delay_s = 0.08 + ri * 0.045
        cls = f"r{ri}"
        css_rules.append(f".{cls} {{ animation: slideIn 0.32s ease-out {delay_s:.3f}s forwards; }}")
        if kind == "header":
            line_start = x_left + len(k) * 7.6 + 14
            row_svg.append(
                f'<g class="nf {cls}">'
                f'<text x="{x_left}" y="{y}" font-family="{FONT_MONO}" font-size="11.8" font-weight="700" fill="{t["fg"]}">{k}</text>'
                f'<line x1="{line_start:.1f}" y1="{y - 4}" x2="{x_right}" y2="{y - 4}" stroke="{t["border"]}" stroke-width="1" />'
                f'</g>'
            )
            y += 22
        else:
            plain_v = re.sub(r"&amp;", "&", v)
            dot_end = x_right - (len(plain_v) * 7.1) - 10
            num_dots = max(2, int((dot_end - dot_x) / 6.7))
            dots = "." * num_dots
            val_col = t["accent"] if k in {"Latest", "Contribs", "Streak"} else t["fg"]
            val_w = "600" if k in {"Latest", "Contribs", "Streak"} else "400"
            if count_spec is not None:
                c_val, c_suf = count_spec
                val_node = smil_count_up(
                    c_val,
                    x_right,
                    y,
                    f'text-anchor="end" font-family="{FONT_MONO}" font-size="11.4" font-weight="{val_w}" fill="{val_col}"',
                    begin=delay_s + 0.15,
                    dur=0.85,
                    frames=14,
                    suffix=c_suf,
                    suffix_attrs=f'font-weight="400" fill="{t["muted"]}"',
                )
            else:
                val_node = (
                    f'<text x="{x_right}" y="{y}" text-anchor="end" font-family="{FONT_MONO}" '
                    f'font-size="11.4" font-weight="{val_w}" fill="{val_col}">{v}</text>'
                )
            row_svg.append(
                f'<g class="nf {cls}">'
                f'<text x="{x_left}" y="{y}" font-family="{FONT_MONO}" font-size="11.4" font-weight="600" fill="{t["key"]}">{esc(k)}</text>'
                f'<text x="{dot_x}" y="{y}" font-family="{FONT_MONO}" font-size="10.8" fill="{t["dots"]}">{dots}</text>'
                f'{val_node}'
                f'</g>'
            )
            y += 19
        ri += 1

    swatches = [
        f'<rect x="{x_left + i * 24}" y="311" width="20" height="10" rx="2" fill="{col}" />'
        for i, col in enumerate(t["swatches"])
    ]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="vishnu@rythamo terminal neofetch stats">
  <style>
    .nf {{ opacity: 0; }}
    @keyframes typeRow {{
      from {{ opacity: 0; transform: translateY(3px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes slideIn {{
      from {{ opacity: 0; transform: translateX(-4px); }}
      to {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes cursorBlink {{
      0%, 50% {{ opacity: 1; }}
      51%, 100% {{ opacity: 0.15; }}
    }}
    .tcur {{ animation: cursorBlink 1.1s steps(1) infinite; }}
    {" ".join(css_rules)}
    {reduced_motion_css()}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <path d="M 0.5,10.5 Q 0.5,0.5 10.5,0.5 H {w - 10.5} Q {w - 0.5},0.5 {w - 0.5},10.5 V 34 H 0.5 Z" fill="{t['bar_bg']}" />
  <line x1="0" y1="34" x2="{w}" y2="34" stroke="{t['border']}" stroke-width="1" />

  <circle cx="20" cy="17" r="4.2" fill="{t['dot_win']}" />
  <circle cx="36" cy="17" r="4.2" fill="{t['dot_win']}" />
  <circle cx="52" cy="17" r="4.2" fill="{t['dot_win']}" />

  <text x="72" y="21" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}">vishnu@rythamo: ~ $ <tspan fill="{t['fg']}" font-weight="600">neofetch</tspan></text>
  <rect class="tcur" x="266" y="11.5" width="6.5" height="11" fill="{t['accent']}" />
  <text x="{w - 20}" y="21" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t['dim']}">updated {esc(stats['updated_at'])}</text>

  <line x1="268" y1="54" x2="268" y2="{h - 22}" stroke="{t['border']}" stroke-width="1" />

  {"".join(ascii_svg)}
  {"".join(row_svg)}
  <g class="nf r{ri - 1}">
    {"".join(swatches)}
  </g>
</svg>
"""


def span_label(s: dict) -> str:
    if not s["length"]:
        return "-"
    return f"{short_date(s['start'])} - {short_date(s['end'])}"


def render_stats_tiles(theme_name: str, stats: dict) -> str:
    """AviVashishta29-inspired 2x3 `$ metric` terminal tile panel with SMIL cubic ease-out count-up."""
    t = THEMES[theme_name]
    w, h = 880, 268
    pad = 16
    bar_h = 34
    cols, rows = 3, 2
    gap = 12
    tile_w = (w - pad * 2 - gap * (cols - 1)) / cols
    tile_h = (h - bar_h - pad * 2 - gap * (rows - 1)) / rows
    pct = int(round((stats["active_days"] / max(stats["total_days"], 1)) * 100))

    cur = stats["current_streak"]
    lng = stats["longest_streak"]
    best = stats["best_day"]

    tiles = [
        ("current streak", cur["length"], " days", span_label(cur), t["accent"]),
        ("longest streak", lng["length"], " days", span_label(lng), t["key"]),
        ("contributions", stats["total_contributions"], "", "last 12 months", t["fg"]),
        ("active days", stats["active_days"], f" / {stats['total_days']}", f"{pct}% of the year", t["fg"]),
        ("best day", best["count"], "", short_date(best["date"]), t["accent"]),
        ("avg / active day", stats["avg_active"], "", "contributions", t["fg"]),
    ]

    parts = []
    for i, (label, val, suf, cap, val_col) in enumerate(tiles):
        col = i % cols
        row = i // cols
        x = pad + col * (tile_w + gap)
        y = bar_h + pad + row * (tile_h + gap)
        start = i * 0.11
        parts.append(f'<g class="tile" style="animation-delay:{start:.2f}s">')
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{tile_w:.1f}" height="{tile_h:.1f}" rx="8" '
            f'fill="{t["tile"]}" stroke="{t["border"]}" stroke-width="1" />'
        )
        parts.append(
            f'<text x="{x + 18:.1f}" y="{y + 26:.1f}" font-family="{FONT_MONO}" '
            f'font-size="11" fill="{t["muted"]}">$ {esc(label)}</text>'
        )
        parts.append(
            smil_count_up(
                val,
                x + 18,
                y + 63,
                f'font-family="{FONT_MONO}" font-size="28" font-weight="700" fill="{val_col}"',
                begin=start + 0.18,
                dur=0.95,
                frames=16,
                suffix=suf,
                suffix_attrs=f'font-size="13" font-weight="400" fill="{t["muted"]}"',
            )
        )
        parts.append(
            f'<text x="{x + 18:.1f}" y="{y + 85:.1f}" font-family="{FONT_MONO}" '
            f'font-size="10.2" fill="{t["dim"]}">{esc(cap)}</text>'
        )
        parts.append("</g>")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Rythamo8055 live GitHub stats">
  <style>
    .tile {{ opacity: 0; animation: tileIn 0.42s cubic-bezier(0.2, 0.7, 0.2, 1) forwards; }}
    @keyframes tileIn {{
      from {{ opacity: 0; transform: translateY(10px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}
    {reduced_motion_css()}
  </style>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <path d="M 0.5,10.5 Q 0.5,0.5 10.5,0.5 H {w - 10.5} Q {w - 0.5},0.5 {w - 0.5},10.5 V {bar_h} H 0.5 Z" fill="{t['bar_bg']}" />
  <line x1="0" y1="{bar_h}" x2="{w}" y2="{bar_h}" stroke="{t['border']}" stroke-width="1" />

  <circle cx="20" cy="17" r="4.2" fill="{t['dot_win']}" />
  <circle cx="36" cy="17" r="4.2" fill="{t['dot_win']}" />
  <circle cx="52" cy="17" r="4.2" fill="{t['dot_win']}" />
  <text x="72" y="21" font-family="{FONT_MONO}" font-size="11" fill="{t['muted']}">vishnu@rythamo: ~ $ <tspan fill="{t['fg']}" font-weight="600">./stats.sh</tspan></text>
  <text x="{w - 20}" y="21" text-anchor="end" font-family="{FONT_MONO}" font-size="10" fill="{t['dim']}">{stats['total_days']}d window</text>

  {"".join(parts)}
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Rythamo8055 wavy banner, neofetch, and stats SVGs.")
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
        (CARDS_DIR / f"stats-{theme_name}.svg").write_text(render_stats_tiles(theme_name, stats), encoding="utf-8")

    print(f"Generated {len(list(CARDS_DIR.glob('*.svg')))} SVGs in {CARDS_DIR}")
    print(
        f"Stats: {stats['repos']} repos · {stats['total_contributions']} contribs · "
        f"active={stats['active_days']}/{stats['total_days']} · best={stats['best_day']['count']} ({stats['best_day']['date']}) · avg={stats['avg_active']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
