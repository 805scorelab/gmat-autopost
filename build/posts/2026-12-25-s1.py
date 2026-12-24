"""Story 2026-12-25-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-24-s1, B: captain and vice-captain from 5 = 5 x 4 = 20).
Question: the units digit of 7^20. Original, verified in build/items/2026-12-25-s1.py. Answer A (1).
Trap D (7). Graphic: the first three powers of 7 as engraved plates with their last digits lit in gold, then a
locked plate for 7^20 (the cycle's length and the answer are not shown)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
from story_studio import make_story, panel, GOLD, IVORY, COPPER, MINT
from kit import typo as Ty

ID = "2026-12-25-s1"
assert 5 * 4 == 20 and pow(7, 20) % 10 == 1 and [pow(7, k) for k in (1, 2, 3)] == [7, 49, 343]


def powers(img, x0, y0, w, h):
    Ty.put(img, "watch the last digit", x0 + w / 2, y0 + 44, 30, 800, (214, 226, 232), "mm")
    items = [("7^1", "", "7"), ("7^2", "4", "9"), ("7^3", "34", "3"), ("7^20", None, "?")]
    cw = (w - 80) / 4
    for i, (lab, head, last) in enumerate(items):
        bx0 = x0 + 20 + i * (cw + 13)
        bx1 = bx0 + cw
        locked = head is None
        panel(img, bx0, y0 + 110, bx1, y0 + 440, fill=(26, 40, 66) if not locked else (40, 30, 26),
              edge=GOLD if locked else (120, 150, 140), alpha=.95, r=22)
        base, exp = lab.split("^")
        Ty.put(img, base, (bx0 + bx1) / 2 - 14, y0 + 190, 58, 900, COPPER, "mm")
        Ty.put(img, exp, (bx0 + bx1) / 2 + 26 + 8 * (len(exp) - 1), y0 + 160, 32, 900, COPPER, "mm")
        cv2.line(img, (int(bx0 + 24), int(y0 + 250)), (int(bx1 - 24), int(y0 + 250)), (90, 110, 120), 2, cv2.LINE_AA)
        if locked:
            Ty.put(img, "ends in", (bx0 + bx1) / 2, y0 + 300, 28, 800, (214, 226, 232), "mm")
            Ty.put(img, "?", (bx0 + bx1) / 2, y0 + 375, 76, 900, GOLD, "mm")
        else:
            num = head + last
            Ty.put(img, num, (bx0 + bx1) / 2, y0 + 320, 52, 900, IVORY, "mm")
            cv2.circle(img, (int((bx0 + bx1) / 2), int(y0 + 395)), 30, GOLD, 3, cv2.LINE_AA)
            Ty.put(img, last, (bx0 + bx1) / 2, y0 + 396, 36, 900, GOLD, "mm")
    Ty.put(img, "...", x0 + 20 + 3 * (cw + 13) - 7, y0 + 275, 30, 900, MINT, "mm")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "5 choices for captain, then 4: 5 x 4 = 20."),
                   kicker="GMAT QUANT  |  NUMBER PROPERTIES", question=["What is the units", "digit of 7^20?"],
                   choices={"A": "1", "B": "3", "C": "5", "D": "7", "E": "9"}, graphic=powers,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
