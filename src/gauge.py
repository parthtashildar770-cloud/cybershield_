"""Builds two separate meters (SVG/HTML): a SAFE meter and a FAKE/RISK meter.

Style: segmented semicircle with rounded ends and small gaps, a needle, and the big percentage below it.
"""
import math

GREEN, YELLOW, ORANGE, RED = "#2e7d32", "#f9a825", "#ef6c00", "#c62828"
FAKE_SEGMENTS = [(0, 25, GREEN), (25, 50, YELLOW), (50, 75, ORANGE), (75, 100, RED)]
SAFE_SEGMENTS = [(0, 25, RED), (25, 50, ORANGE), (50, 75, YELLOW), (75, 100, GREEN)]
CX, CY, R, THICK, RC, GAP = 150, 150, 104, 24, 5, 6  # centre radius, thickness, corner radius, gap (px)
MUTED = "#8892a6"
EDGE = RC / R  # radians trimmed at the two outer ends of the meter


def _xy(angle, r=R):
    return CX + r * math.cos(angle), CY - r * math.sin(angle)


def _segment(a, b, color):
    """Annular sector with rounded corners (filled shape + same-colour round-joined stroke)."""
    ro, ri = R + THICK / 2 - RC, R - THICK / 2 + RC
    trim = RC / R + GAP / R / 2
    a0 = math.pi * (1 - a / 100) - (EDGE if a == 0 else trim)
    a1 = math.pi * (1 - b / 100) + (EDGE if b == 100 else trim)
    ox0, oy0 = _xy(a0, ro)
    ox1, oy1 = _xy(a1, ro)
    ix1, iy1 = _xy(a1, ri)
    ix0, iy0 = _xy(a0, ri)
    return (f'<path d="M {ox0:.1f} {oy0:.1f} A {ro} {ro} 0 0 1 {ox1:.1f} {oy1:.1f} L {ix1:.1f} {iy1:.1f} '
            f'A {ri} {ri} 0 0 0 {ix0:.1f} {iy0:.1f} Z" fill="{color}" stroke="{color}" '
            f'stroke-width="{2 * RC}" stroke-linejoin="round"/>')


def _zone_color(value, segments):
    for a, b, c in segments:
        if value < b:
            return c
    return segments[-1][2]


def _meter(value, segments, left, right, sub):
    value = max(0, min(100, int(value)))
    color = _zone_color(value, segments)
    arcs = "".join(_segment(a, b, c) for a, b, c in segments)
    nx, ny = _xy(math.pi * (1 - value / 100), 96)
    plain = sub.replace("&middot;", "-")
    pw = len(plain) * 9.4 + 34  # pill width for the highlighted line
    txt = "#1f2937" if color == YELLOW else "#ffffff"
    lx, _ = _xy(math.pi)
    rx, _ = _xy(0)
    return f"""
<svg viewBox="0 0 300 250" style="flex:1;min-width:0;max-width:430px">
  {arcs}
  <line x1="{CX}" y1="{CY}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#ffffff" stroke-width="9" stroke-linecap="round"/>
  <line x1="{CX}" y1="{CY}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#1e293b" stroke-width="5" stroke-linecap="round"/>
  <circle cx="{CX}" cy="{CY}" r="12" fill="#1e293b" stroke="#ffffff" stroke-width="3"/>
  <text x="{lx:.0f}" y="176" font-size="11" fill="{MUTED}" text-anchor="middle">{left}</text>
  <text x="{rx:.0f}" y="176" font-size="11" fill="{MUTED}" text-anchor="middle">{right}</text>
  <text x="{CX}" y="206" font-size="44" font-weight="300" fill="{color}" text-anchor="middle">{value}<tspan font-size="24">%</tspan></text>
  <rect x="{CX - pw / 2:.0f}" y="220" width="{pw:.0f}" height="28" rx="14" fill="{color}"/>
  <text x="{CX}" y="239" font-size="13" font-weight="700" letter-spacing="1" fill="{txt}" text-anchor="middle">{sub}</text>
</svg>"""


def gauge_html(score, category):
    """score = risk score 0-100. One meter: big number = risk %, subtitle also shows the safe %."""
    score = max(0, min(100, int(score)))
    meter = _meter(score, FAKE_SEGMENTS, "SAFE", "FAKE",
                   f"{category.upper()} RISK &middot; {100 - score}% SAFE")
    return f'<div style="display:flex;justify-content:center;font-family:sans-serif;background:transparent">{meter}</div>'
