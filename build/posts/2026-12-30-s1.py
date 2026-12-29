"""Story 2026-12-30-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-29-s1, C: powers of 2 leave 2, 4, 1 on division by 7; 50 = 3 x 16 + 2, so 4).
Question: x, y positive integers, xy = 24, x - y = 5, x + y? Original, verified in build/items/2026-12-30-s1.py.
Answer C (11). Trap B (10). Graphic: a copper rectangle of area 24 with sides x and y and a gold bar showing
x - y = 5; it is not drawn to scale, so the sides are not given away."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
from story_studio import make_story, panel, GOLD, IVORY, COPPER, MINT
from kit import typo as Ty

ID = "2026-12-30-s1"
assert [(x, 24 // x) for x in range(1, 25) if 24 % x == 0 and x - 24 // x == 5] == [(8, 3)]


def rect(img, x0, y0, w, h):
    L, T, W, H = int(x0 + 90), int(y0 + 60), 520, 240
    ov = img.copy()
    cv2.rectangle(ov, (L, T), (L + W, T + H), (40, 70, 120), -1)
    cv2.addWeighted(ov, .55, img, .45, 0, img)
    cv2.rectangle(img, (L, T), (L + W, T + H), COPPER, 6, cv2.LINE_AA)
    Ty.put(img, "area  x · y = 24", L + W / 2, T + H / 2, 46, 900, IVORY, "mm")
    # side labels
    Ty.put(img, "x", L + W / 2, T + H + 44, 48, 900, MINT, "mm")
    cv2.line(img, (L, T + H + 14), (L + W, T + H + 14), MINT, 3, cv2.LINE_AA)
    Ty.put(img, "y", L + W + 44, T + H / 2, 48, 900, MINT, "mm")
    cv2.line(img, (L + W + 14, T), (L + W + 14, T + H), MINT, 3, cv2.LINE_AA)
    bx = x0 + w - 130
    panel(img, int(bx - 105), int(T + 10), int(bx + 105), int(T + 230), fill=(30, 26, 16), edge=GOLD, alpha=.9, r=20)
    Ty.put(img, "x - y = 5", bx, T + 70, 36, 900, GOLD, "mm")
    Ty.put(img, "x + y", bx, T + 135, 40, 900, IVORY, "mm")
    Ty.put(img, "?", bx, T + 190, 60, 900, GOLD, "mm")
    Ty.put(img, "not drawn to scale", L + W / 2, T + H + 100, 24, 700, (200, 212, 222), "mm")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "2, 4, 1 repeats on ÷ 7; 50 = 3 x 16 + 2, so 4."),
                   kicker="GMAT QUANT  |  FACTOR PAIRS", question=["Positive integers x, y:", "xy = 24, x - y = 5. x + y?"],
                   choices={"A": "9", "B": "10", "C": "11", "D": "13", "E": "14"}, graphic=rect,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
