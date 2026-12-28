"""Story 2026-12-29-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-28-s1, B: rates 1/3 + 1/6 = 1/2 tank per hour, so 2 h).
Question: remainder of 2^50 divided by 7? Original, verified in build/items/2026-12-29-s1.py. Answer C (4).
Trap B (2). Graphic: a copper ring of three remainder slots fed by 2^1, 2^2, 2^3 (2, 4, 1), and 2^50 waiting at
the top with a gold "?" (which slot it lands on is not shown)."""
import math
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
from story_studio import make_story, panel, GOLD, IVORY, COPPER, MINT
from kit import typo as Ty

ID = "2026-12-29-s1"
assert [pow(2, k) % 7 for k in (1, 2, 3, 4, 5, 6)] == [2, 4, 1, 2, 4, 1] and pow(2, 50) % 7 == 4


def cycle(img, x0, y0, w, h):
    cx, cy, R = x0 + w / 2 - 120, y0 + h / 2 + 20, 150
    cv2.circle(img, (int(cx), int(cy)), R, COPPER, 6, cv2.LINE_AA)
    for j, (pw, rem) in enumerate((("2¹", "2"), ("2²", "4"), ("2³", "1"))):
        a = -math.pi / 2 + j * 2 * math.pi / 3
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        cv2.circle(img, (int(px), int(py)), 58, (24, 40, 64), -1, cv2.LINE_AA)
        cv2.circle(img, (int(px), int(py)), 58, GOLD, 4, cv2.LINE_AA)
        Ty.put(img, rem, px, py, 52, 900, IVORY, "mm")
        Ty.put(img, pw, px + (0 if j == 0 else 92 * math.cos(a)), py + (-86 if j == 0 else 92 * math.sin(a) + 10),
               34, 850, MINT, "mm")
    # arrows along the ring: the cycle repeats
    for j in range(3):
        a = -math.pi / 2 + (j + .5) * 2 * math.pi / 3
        px, py = cx + R * math.cos(a), cy + R * math.sin(a)
        d = (-math.sin(a), math.cos(a))
        cv2.arrowedLine(img, (int(px - 16 * d[0]), int(py - 16 * d[1])), (int(px + 16 * d[0]), int(py + 16 * d[1])),
                        GOLD, 4, cv2.LINE_AA, tipLength=.8)
    Ty.put(img, "remainders on ÷ 7", cx, cy - 6, 24, 800, (200, 212, 222), "mm")
    bx = x0 + w - 150
    panel(img, int(bx - 110), int(cy - 110), int(bx + 110), int(cy + 110), fill=(30, 26, 16), edge=GOLD, alpha=.9, r=20)
    Ty.put(img, "2⁵⁰", bx, cy - 40, 56, 900, IVORY, "mm")
    Ty.put(img, "?", bx, cy + 44, 80, 900, GOLD, "mm")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "Rates 1/3 + 1/6 = 1/2 tank per hour, so 2 h."),
                   kicker="GMAT QUANT  |  REMAINDERS", question=["Remainder when 2⁵⁰", "is divided by 7?"],
                   choices={"A": "1", "B": "2", "C": "4", "D": "5", "E": "6"}, graphic=cycle,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
