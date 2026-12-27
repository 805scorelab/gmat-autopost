"""Story 2026-12-28-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-27-s1, C: 100 up 20% is 120, down 20% of 120 is 96, net -4%).
Question: tap A fills a tank in 3 h, tap B in 6 h; both together? Original, verified in build/items/2026-12-28-s1.py.
Answer B (2 h). Trap D (4.5 h, the average). Graphic: two copper taps over two full glass tanks labelled 3 h and 6 h,
and a third tank with both taps over it and a gold "?" (no level or time shown)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
import numpy as np
from story_studio import make_story, panel, GOLD, IVORY, COPPER, MINT
from kit import typo as Ty

ID = "2026-12-28-s1"
assert 100 * 120 * 80 == 960000 and 1 / 3 + 1 / 6 == 0.5


def tanks(img, x0, y0, w, h):
    WATER, GLASS = (70, 150, 190), (150, 196, 214)

    def tap(cx, top, col):
        cv2.rectangle(img, (int(cx - 50), int(top)), (int(cx + 14), int(top + 22)), col, -1, cv2.LINE_AA)
        cv2.rectangle(img, (int(cx - 8), int(top + 22)), (int(cx + 14), int(top + 48)), col, -1, cv2.LINE_AA)
        cv2.circle(img, (int(cx - 30), int(top - 8)), 12, col, -1, cv2.LINE_AA)
        for k in range(4):                                       # a short stream of drops
            cv2.circle(img, (int(cx + 3), int(top + 62 + k * 18)), 5, WATER, -1, cv2.LINE_AA)

    def tank(cx, top, tw, th, fill):
        panel(img, int(cx - tw / 2), int(top), int(cx + tw / 2), int(top + th), fill=(18, 34, 56), edge=GLASS,
              alpha=.9, r=12)
        if fill > 0:
            fy = top + th - th * fill
            panel(img, int(cx - tw / 2 + 8), int(fy), int(cx + tw / 2 - 8), int(top + th - 8), fill=WATER,
                  edge=(120, 190, 220), alpha=.75, r=8)

    base = y0 + h - 60
    th = 220
    # left: tap A over its tank, right of it tap B
    cA, cB, cC = x0 + 140, x0 + 360, x0 + w - 190
    for cx, lab, col in ((cA, "A: 3 h", COPPER), (cB, "B: 6 h", GOLD)):
        tap(cx, y0 + 96, col)
        tank(cx, base - th, 150, th, .96)
        Ty.put(img, lab, cx, base + 32, 36, 900, IVORY, "mm")
    Ty.put(img, "alone: full in", (cA + cB) / 2, y0 + 34, 28, 800, MINT, "mm")
    # right: one tank, both taps
    tap(cC - 30, y0 + 96, COPPER)
    tap(cC + 80, y0 + 96, GOLD)
    tank(cC, base - th, 150, th, 0)
    Ty.put(img, "?", cC, base - th / 2, 110, 900, GOLD, "mm")
    Ty.put(img, "together", cC, y0 + 34, 28, 800, MINT, "mm")
    Ty.put(img, "A + B: ? h", cC, base + 32, 36, 900, GOLD, "mm")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "$100 up 20% is $120. Down 20% of 120 is $96: -4%."),
                   kicker="GMAT QUANT  |  WORK RATES", question=["Tap A fills a tank in 3 h,", "tap B in 6 h. Both?"],
                   choices={"A": "1.5 h", "B": "2 h", "C": "3 h", "D": "4.5 h", "E": "9 h"}, graphic=tanks,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
