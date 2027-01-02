"""Cover for the capsule machine (studio-capsule-v1): a red capsule machine with a glass globe of capsules and one gold
star charm beside it, the one you wait for. Clean cover standard (film_cover.py): one title, one drawn object, flat
ground, handle."""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from film_cover import make  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
TINTS = ["#f07882", "#78c8e6", "#fad26e", "#aa96f0", "#82d28c", "#f6a05a"]


def art():
    cx, cy, R = 300.0, 250.0, 190.0
    caps = []
    d = 50.0
    k = 0
    for r in range(9):
        y = cy + R - 34 - r * d * .87
        for c in range(-5, 6):
            x = cx + (c + (r % 2) * .5) * d
            if math.hypot(x - cx, y - cy) < R - 30 and y > cy - 70:
                t = TINTS[k % 6]
                k += 1
                caps.append(f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="#ece0cc"/>'
                            f'<path d="M{x - 22:.1f} {y:.1f} A22 22 0 0 1 {x + 22:.1f} {y:.1f} Z" fill="{t}"/>'
                            f'<circle cx="{x - 8:.1f}" cy="{y - 10:.1f}" r="5" fill="#fff" opacity=".7"/></g>')
    star = []
    sx, sy, sr = 520.0, 520.0, 70.0
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = sr if i % 2 == 0 else sr * .45
        star.append(f"{sx + rr * math.cos(a):.1f},{sy + rr * math.sin(a):.1f}")
    return (f'<svg width="640" height="640" viewBox="0 0 640 640" xmlns="http://www.w3.org/2000/svg">'
            f'<defs><linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="#e2424a"/>'
            f'<stop offset="1" stop-color="#9a1e28"/></linearGradient></defs>'
            f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#2a3e40"/>' + "".join(caps) +
            f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#e6f0f6" stroke-width="6"/>'
            f'<path d="M{cx - 120} {cy - 120} A170 170 0 0 1 {cx - 20} {cy - 168}" stroke="#fff" stroke-width="12" '
            f'fill="none" stroke-linecap="round" opacity=".8"/>'
            f'<rect x="150" y="{cy + R - 10}" width="300" height="26" rx="4" fill="#d2d6de"/>'
            f'<path d="M160 {cy + R + 16} L440 {cy + R + 16} L465 620 L135 620 Z" fill="url(#b)"/>'
            f'<circle cx="300" cy="520" r="44" fill="#c8ccd4"/><circle cx="300" cy="520" r="34" fill="#9aa0aa"/>'
            f'<rect x="290" y="478" width="20" height="44" rx="8" fill="#f0f2f6"/>'
            f'<rect x="250" y="575" width="100" height="34" rx="10" fill="#3a1416"/>'
            f'<polygon points="{" ".join(star)}" fill="#fac446" stroke="#fff0c0" stroke-width="5"/></svg>')


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ROOT / "build" / "out" / "sl-capsule-v1" / "sl-capsule-v1-cover.jpg"
    make(out, "How many for all *6?*", ground="forest", art=art())
