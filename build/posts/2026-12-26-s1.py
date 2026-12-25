"""Story 2026-12-26-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-25-s1, A: the last digits of powers of 7 cycle 7, 9, 3, 1; 20 is a multiple of 4, so 1).
Question: four numbers average 15; a fifth makes the average 17; what is x? (a fifth number x) Original, verified in
build/items/2026-12-26-s1.py. Answer D (25). Trap A (17). Graphic: four copper columns level at 15 on a scale,
a gold dashed line at the new average 17, and a locked fifth column (its height is not shown)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
from story_studio import make_story, panel, GOLD, IVORY, COPPER, MINT
from kit import typo as Ty

ID = "2026-12-26-s1"
assert pow(7, 20) % 10 == 1 and 5 * 17 - 4 * 15 == 25


def columns(img, x0, y0, w, h):
    Ty.put(img, "the average rises from 15 to 17", x0 + w / 2, y0 + 40, 30, 800, (214, 226, 232), "mm")
    base, top = y0 + 440, y0 + 110            # scale 0..20 mapped to base..top
    def yv(v):
        return base - (base - top) * v / 20
    gx0, gx1 = x0 + 110, x0 + w - 40
    for v in (0, 5, 10, 15, 20):
        yy = int(yv(v))
        cv2.line(img, (int(gx0 - 10), yy), (int(gx1), yy), (60, 80, 96), 1, cv2.LINE_AA)
        Ty.put(img, str(v), gx0 - 24, yy, 26, 800, (150, 170, 180), "rm")
    cw = (gx1 - gx0 - 40) / 5
    for i in range(5):
        bx0 = gx0 + 20 + i * cw + 10
        bx1 = bx0 + cw - 20
        if i < 4:
            panel(img, int(bx0), int(yv(15)), int(bx1), int(base), fill=(150, 88, 52), edge=(214, 150, 96), alpha=.95, r=10)
            Ty.put(img, "15", (bx0 + bx1) / 2, yv(15) + 34, 32, 900, IVORY, "mm")
        else:
            panel(img, int(bx0), int(yv(20) + 6), int(bx1), int(base), fill=(40, 30, 26), edge=GOLD, alpha=.9, r=10)
            Ty.put(img, "x", (bx0 + bx1) / 2, yv(10), 76, 900, GOLD, "mm")
            Ty.put(img, "new", (bx0 + bx1) / 2, base + 26, 26, 800, GOLD, "mm")
    y17 = int(yv(17))
    for xx in range(int(gx0), int(gx1), 22):
        cv2.line(img, (xx, y17), (min(xx + 12, int(gx1)), y17), MINT, 3, cv2.LINE_AA)
    Ty.put(img, "average 17", gx0 + 8, y17 - 22, 26, 900, MINT, "lm")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("A", "Last digits of 7^n cycle 7, 9, 3, 1. 20 = 4 x 5, so 1."),
                   kicker="GMAT QUANT  |  AVERAGES", question=["4 numbers average 15.", "Add x: average 17. x = ?"],
                   choices={"A": "17", "B": "19", "C": "21", "D": "25", "E": "27"}, graphic=columns,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
