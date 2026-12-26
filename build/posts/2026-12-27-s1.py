"""Story 2026-12-27-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-26-s1, D: sum after 5 x 17 = 85, sum before 4 x 15 = 60, so x = 25).
Question: a price rises 20%, then falls 20%; net change? Original, verified in build/items/2026-12-27-s1.py.
Answer C (-4%). Trap A (0%). Graphic: a copper price bar at 100, an arrow up to a taller bar marked +20%, an arrow
down marked -20% to a locked third bar whose height is not shown, with a dashed line at the starting level."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
from story_studio import make_story, panel, GOLD, IVORY, COPPER, MINT
from kit import typo as Ty

ID = "2026-12-27-s1"
assert 5 * 17 - 4 * 15 == 25 and 100 * 12 * 8 == 9600


def bars(img, x0, y0, w, h):
    base, top = y0 + h - 50, y0 + 100            # scale 0..130 mapped to base..top
    def yv(v):
        return base - (base - top) * v / 130
    cw = 170
    xs = [x0 + 110, x0 + w / 2 - cw / 2, x0 + w - 110 - cw]
    y100 = int(yv(100))
    for xx in range(int(x0 + 60), int(x0 + w - 60), 22):
        cv2.line(img, (xx, y100), (xx + 12, y100), MINT, 3, cv2.LINE_AA)
    Ty.put(img, "start", x0 + 64, y100 - 20, 24, 900, MINT, "lm")
    panel(img, int(xs[0]), y100, int(xs[0] + cw), int(base), fill=(150, 88, 52), edge=(214, 150, 96), alpha=.95, r=10)
    Ty.put(img, "$100", xs[0] + cw / 2, y100 + 100, 40, 900, IVORY, "mm")
    y120 = int(yv(120))
    panel(img, int(xs[1]), y120, int(xs[1] + cw), int(base), fill=(170, 100, 58), edge=(230, 168, 110), alpha=.95, r=10)
    Ty.put(img, "$120", xs[1] + cw / 2, y120 + 100, 40, 900, IVORY, "mm")
    panel(img, int(xs[2]), int(yv(120)), int(xs[2] + cw), int(base), fill=(40, 30, 26), edge=GOLD, alpha=.9, r=10)
    Ty.put(img, "?", xs[2] + cw / 2, yv(64), 92, 900, GOLD, "mm")
    # arrows between bars
    def arrow(xa, ya, xb, yb, col):
        cv2.arrowedLine(img, (int(xa), int(ya)), (int(xb), int(yb)), col, 5, cv2.LINE_AA, tipLength=.18)
    arrow(xs[0] + cw + 14, y100 - 6, xs[1] - 14, y120 + 14, COPPER)
    Ty.put(img, "+20%", (xs[0] + cw + xs[1]) / 2, y120 - 70, 36, 900, COPPER, "mm")
    arrow(xs[1] + cw + 14, y120 + 14, xs[2] - 14, y100 - 6, GOLD)
    Ty.put(img, "-20%", (xs[1] + cw + xs[2]) / 2, y120 - 70, 36, 900, GOLD, "mm")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "Sum after 5 x 17 = 85, before 4 x 15 = 60. x = 25."),
                   kicker="GMAT QUANT  |  PERCENT CHANGE", question=["A price rises 20%, then", "falls 20%. Net change?"],
                   choices={"A": "0%", "B": "-2%", "C": "-4%", "D": "-5%", "E": "+4%"}, graphic=bars,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
