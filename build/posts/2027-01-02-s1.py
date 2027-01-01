"""Story 2027-01-02-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2027-01-01-s1, B: x odd and 3x < 17, so (1, 7), (3, 4), (5, 1)).
Question: x is an integer and |x - 4| < 3: how many values? Original, verified in build/items/2027-01-02-s1.py.
Answer C (5). Trap E (7). Graphic: a number line 0 to 8 with 4 marked and a gold reach of 3 each way; the ends
1 and 7 carry "in or out?", so the count is not given away."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
from story_studio import make_story, Ty, GOLD, COPPER, IVORY, MINT

ID = "2027-01-02-s1"
assert sum(1 for x in range(-50, 51) if abs(x - 4) < 3) == 5


def number_line(img, x0, y0, w, h):
    lo, hi = 0, 8
    ax0, ax1 = x0 + 70, x0 + w - 70
    ya = y0 + 280
    X = lambda v: ax0 + (v - lo) / (hi - lo) * (ax1 - ax0)
    cv2.line(img, (int(ax0 - 30), ya), (int(ax1 + 30), ya), (200, 210, 220), 4, cv2.LINE_AA)
    for v in range(lo, hi + 1):
        big = v == 4
        if v not in (1, 7): cv2.line(img, (int(X(v)), ya - (22 if big else 14)), (int(X(v)), ya + (22 if big else 14)),
                 COPPER if big else (200, 210, 220), 4 if big else 3, cv2.LINE_AA)
        Ty.put(img, str(v), X(v), ya + 58, 40 if big else 32, 900 if big else 700, COPPER if big else (214, 222, 230), "mm",
               tag=f"nl{v}")
    cv2.circle(img, (int(X(4)), ya), 16, COPPER, -1, cv2.LINE_AA)
    yr = ya - 110                                   # the reach of 3 on each side, as two gold arcs
    for s in (-1, 1):
        xa, xb = X(4), X(4 + 3 * s)
        cv2.ellipse(img, (int((xa + xb) / 2), ya - 20), (int(abs(xb - xa) / 2), 90), 0, 180, 360, GOLD, 4, cv2.LINE_AA)
        Ty.put(img, "less than 3", (xa + xb) / 2, yr - 14, 30, 800, GOLD, "mm", tag=f"reach{s}")
        cv2.circle(img, (int(xb), ya), 15, (14, 24, 44), -1, cv2.LINE_AA)
        cv2.circle(img, (int(xb), ya), 15, GOLD, 4, cv2.LINE_AA)
        Ty.put(img, "in or out?", xb, ya + 118, 28, 900, MINT, "mm", tag=f"io{s}")
    Ty.put(img, "integers only", x0 + w / 2, y0 + 60, 30, 800, IVORY, "mm", tag="int")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "x odd and 3x < 17: (1, 7), (3, 4), (5, 1). Three pairs."),
                   kicker="GMAT QUANT  |  ABSOLUTE VALUE", question=["x is an integer and", "|x - 4| < 3. How many x?"],
                   choices={"A": "3", "B": "4", "C": "5", "D": "6", "E": "7"},
                   graphic=number_line,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
