#!/usr/bin/env python3
"""Generate profile/skills.svg — the self-hosted skills icon strip.

The icon geometry is vendored in scripts/skills-icons.json so generation needs
no network access and the README never loads a third-party image again.

Icon artwork: Simple Icons (https://simpleicons.org), CC0 1.0 Universal.
Edit scripts/skills-icons.json (or re-vendor it) and run:

    python scripts/gen_skills_svg.py

Options:
    --dark   resolve the dark-mode palette into the output (preview only)
    --out    write somewhere other than profile/skills.svg
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "scripts" / "skills-icons.json"
DEFAULT_OUT = ROOT / "profile" / "skills.svg"

GRID_COLS = 13
ICON_SIZE = 44
GAP = 20
PADDING = 24

LIGHT_FALLBACK = "#24292f"
DARK_FALLBACK = "#c9d1d9"
DARK_LUMINANCE_MAX = 0.15  # icons darker than this get the light grey in dark mode


def relative_luminance(hex_color: str) -> float:
    """WCAG relative luminance of a #rrggbb colour."""
    h = hex_color.lstrip("#")
    channels = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = channels
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build(icons: list[dict], force_dark: bool = False) -> str:
    count = len(icons)
    cols = min(GRID_COLS, count)
    rows = math.ceil(count / GRID_COLS)
    width = PADDING * 2 + cols * ICON_SIZE + (cols - 1) * GAP
    height = PADDING * 2 + rows * ICON_SIZE + (rows - 1) * GAP
    scale = ICON_SIZE / 24

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        'viewBox="0 0 {w} {h}" role="img" aria-label="Skills">'.format(w=width, h=height),
        "  <title>Skills</title>",
    ]
    if not force_dark:
        parts += [
            "  <style>",
            "    @media (prefers-color-scheme: dark) {",
            "      g.adapt { fill: %s; }" % DARK_FALLBACK,
            "    }",
            "  </style>",
        ]

    for index, icon in enumerate(icons):
        row, col = divmod(index, GRID_COLS)
        in_row = min(GRID_COLS, count - row * GRID_COLS)
        row_width = in_row * ICON_SIZE + (in_row - 1) * GAP
        x = (width - row_width) / 2 + col * (ICON_SIZE + GAP)
        y = PADDING + row * (ICON_SIZE + GAP)

        fill = icon["hex"]
        adapt = relative_luminance(fill) < DARK_LUMINANCE_MAX
        if force_dark and adapt:
            fill = DARK_FALLBACK
        css_class = ' class="adapt"' if adapt and not force_dark else ""

        parts.append(
            '  <g transform="translate({x} {y}) scale({s})" fill="{f}"{c}>'
            "<title>{t}</title>"
            '<path d="{d}"/>'
            "</g>".format(
                x=round(x, 2), y=round(y, 2), s=round(scale, 5), f=fill,
                c=css_class, t=esc(icon["title"]), d=icon["d"],
            )
        )

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dark", action="store_true", help="resolve dark palette")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    icons = json.loads(SOURCE.read_text(encoding="utf-8"))
    svg = build(icons, force_dark=args.dark)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(svg, encoding="utf-8")
    print("wrote %s (%d icons, %d bytes)" % (args.out, len(icons), len(svg.encode("utf-8"))))


if __name__ == "__main__":
    main()
