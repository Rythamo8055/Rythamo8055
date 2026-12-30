#!/usr/bin/env python3
"""
Generate minimal, GitHub-native dual-theme SVG assets for Rythamo8055.

Assets produced (4 SVGs total):
  - cards/banner-{dark,light}.svg : Official Rythamo >_ STUDIO V2 lockup with animated wavy rhythm line
  - cards/cta-{dark,light}.svg    : One focused, clickable contact CTA card

Zero external dependencies (Python 3 stdlib only).
"""

from __future__ import annotations

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = REPO_ROOT / "cards"
LOCKUP_SRC = Path(__file__).resolve().parent / "lockup_v2_source.svg"

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "surface": "#161b22",
        "border": "#30363d",
        "fg": "#e6edf3",
        "muted": "#8b949e",
        "ink_lockup": "#f2e7e1",
        "wave": "#6b73e8",
        "cta_bg": "#ff9b29",
        "cta_fg": "#161968",
        "accent": "#ff9b29",
    },
    "light": {
        "bg": "#ffffff",
        "surface": "#f6f8fa",
        "border": "#d0d7de",
        "fg": "#1f2328",
        "muted": "#59636e",
        "ink_lockup": "#2329a8",
        "wave": "#ff9b29",
        "cta_bg": "#2329a8",
        "cta_fg": "#f2e7e1",
        "accent": "#2329a8",
    },
}

FONT_SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Source Code Pro', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"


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


def m3_asym_path(x: float, y: float, w: float, h: float, r_tl: float, r_tr: float, r_br: float, r_bl: float) -> str:
    return (
        f"M {x + r_tl:.1f},{y:.1f} "
        f"H {x + w - r_tr:.1f} Q {x + w:.1f},{y:.1f} {x + w:.1f},{y + r_tr:.1f} "
        f"V {y + h - r_br:.1f} Q {x + w:.1f},{y + h:.1f} {x + w - r_br:.1f},{y + h:.1f} "
        f"H {x + r_bl:.1f} Q {x:.1f},{y + h:.1f} {x:.1f},{y + h - r_bl:.1f} "
        f"V {y + r_tl:.1f} Q {x:.1f},{y:.1f} {x + r_tl:.1f},{y:.1f} Z"
    )


def render_cta(theme_name: str) -> str:
    """Single clean, focused CTA card using GitHub-native neutrals + M3 asymmetric button."""
    t = THEMES[theme_name]
    w, h = 880, 122
    btn_path = m3_asym_path(626, 38, 222, 46, 6, 18, 6, 18)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Contact Vishnu Vardhan M at Rythamo Studio">
  <style>
    .cta {{ opacity: 0; animation: fadeIn 0.45s ease-out 0.12s forwards; }}
    @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    {reduced_motion_css()}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <rect x="0.5" y="0.5" width="4" height="{h - 1}" rx="2" fill="{t['wave']}" />
  <g class="cta">
    <text x="32" y="48" font-family="{FONT_SANS}" font-size="18.5" font-weight="700" letter-spacing="-0.015em" fill="{t['fg']}">High LLM bill, monthly SaaS rent, or an app to ship?</text>
    <text x="32" y="75" font-family="{FONT_SANS}" font-size="13.5" font-weight="400" fill="{t['muted']}">Send your repo or scope. I reply with what to cut, fix, or build first.</text>
    <text x="32" y="99" font-family="{FONT_MONO}" font-size="11" font-weight="500" fill="{t['accent']}">vishnuvardhanthe8055@gmail.com</text>
    <path d="{btn_path}" fill="{t['cta_bg']}" />
    <text x="737" y="66" text-anchor="middle" font-family="{FONT_SANS}" font-size="13.5" font-weight="700" fill="{t['cta_fg']}">Start a conversation →</text>
  </g>
</svg>
"""


def main() -> int:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    # Remove old neofetch / stats / activity SVGs
    for old in CARDS_DIR.glob("*.svg"):
        old.unlink()

    for theme_name in ("dark", "light"):
        (CARDS_DIR / f"banner-{theme_name}.svg").write_text(render_banner(theme_name), encoding="utf-8")
        (CARDS_DIR / f"cta-{theme_name}.svg").write_text(render_cta(theme_name), encoding="utf-8")

    print(f"Generated {len(list(CARDS_DIR.glob('*.svg')))} SVGs in {CARDS_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
