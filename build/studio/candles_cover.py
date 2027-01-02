"""Cover for the last candle (studio-candles-v1): a ring of 41 candles, all out but one, still burning.
Clean cover standard (film_cover.py): one title, one drawn object, flat ground, handle."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]


def art():
    parts = ['<svg width="640" height="640" viewBox="0 0 640 640" xmlns="http://www.w3.org/2000/svg">',
             '<defs><radialGradient id="g" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffc85a" stop-opacity=".75"/>'
             '<stop offset="1" stop-color="#ffc85a" stop-opacity="0"/></radialGradient></defs>',
             '<ellipse cx="320" cy="350" rx="300" ry="250" fill="#15141a" stroke="#34303a" stroke-width="5"/>']
    items = []
    for c in range(1, 42):
        a = -math.pi / 2 + (c - 1) * 2 * math.pi / 41
        x, y = 320 + 235 * math.cos(a), 350 + 185 * math.sin(a)
        s = .8 + .4 * (y - 165) / 370
        items.append((y, c, x, s))
    for y, c, x, s in sorted(items):
        w, h = 16 * s, 44 * s
        lit = c == 19
        body = "#f4ead6" if lit else "#6e665c"
        if lit:
            parts.append(f'<circle cx="{x:.1f}" cy="{y - h - 14 * s:.1f}" r="{70 * s:.1f}" fill="url(#g)"/>')
        parts.append(f'<rect x="{x - w / 2:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{3 * s:.1f}" fill="{body}"/>')
        parts.append(f'<line x1="{x:.1f}" y1="{y - h:.1f}" x2="{x:.1f}" y2="{y - h - 6 * s:.1f}" stroke="#2a2220" stroke-width="{2 * s:.1f}"/>')
        if lit:
            fx, fy = x, y - h - 8 * s
            parts.append(f'<path d="M{fx:.1f} {fy - 30 * s:.1f} C{fx + 11 * s:.1f} {fy - 12 * s:.1f} {fx + 9 * s:.1f} {fy:.1f} {fx:.1f} {fy:.1f} '
                         f'C{fx - 9 * s:.1f} {fy:.1f} {fx - 11 * s:.1f} {fy - 12 * s:.1f} {fx:.1f} {fy - 30 * s:.1f} Z" fill="#ffb347"/>')
            parts.append(f'<ellipse cx="{fx:.1f}" cy="{fy - 8 * s:.1f}" rx="{4 * s:.1f}" ry="{8 * s:.1f}" fill="#fff4d6"/>')
    parts.append('</svg>')
    return "".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-candles-v1" / "sl-candles-v1-cover.jpg"
    make(out, "Which candle burns *last?*", ground="black", art=art())
