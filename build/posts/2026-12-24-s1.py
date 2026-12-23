"""Story 2026-12-24-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-23-s1, C: 15% of 60 = 10% (6) + 5% (3) = 9).
Question: a team of 5 picks a captain and a vice-captain; how many ways? Original, verified in
build/items/2026-12-24-s1.py (permutations). Answer B (20). Trap A (10, unordered pairs).
Graphic: five numbered player medallions and two empty ranked plaques (no answer shown)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
import numpy as np
from story_studio import make_story, panel, GOLD, IVORY, COPPER, MINT
from kit import typo as Ty

ID = "2026-12-24-s1"
assert 60 * 10 // 100 + 60 * 5 // 100 == 9 and 5 * 4 == 20


def team(img, x0, y0, w, h):
    cy = y0 + 140
    xs = [x0 + w * (i + 1) / 6 for i in range(5)]
    for i, cx in enumerate(xs):
        cv2.circle(img, (int(cx), int(cy + 8)), 62, (8, 14, 26), -1, cv2.LINE_AA)        # contact shadow
        cv2.circle(img, (int(cx), int(cy)), 62, (196, 122, 70), -1, cv2.LINE_AA)
        cv2.circle(img, (int(cx), int(cy)), 62, GOLD, 4, cv2.LINE_AA)
        cv2.circle(img, (int(cx), int(cy)), 50, (232, 178, 120), 2, cv2.LINE_AA)
        cv2.circle(img, (int(cx), int(cy - 16)), 15, (40, 26, 20), -1, cv2.LINE_AA)      # player glyph: head
        cv2.ellipse(img, (int(cx), int(cy + 26)), (28, 20), 0, 180, 360, (40, 26, 20), -1, cv2.LINE_AA)
        Ty.put(img, str(i + 1), cx, cy + 92, 30, 900, IVORY, "mm")
    Ty.put(img, "5 players", x0 + w / 2, y0 + 40, 30, 800, (214, 226, 232), "mm")
    py = y0 + 300
    for j, (lab, col) in enumerate((("CAPTAIN", GOLD), ("VICE-CAPTAIN", MINT))):
        bx0 = x0 + 60 + j * (w - 120) / 2 + 20
        bx1 = bx0 + (w - 120) / 2 - 40
        panel(img, bx0, py, bx1, py + 150, fill=(26, 40, 66), edge=col, alpha=.95, r=20)
        Ty.put(img, lab, (bx0 + bx1) / 2, py + 40, 28, 900, col, "mm")
        Ty.put(img, "?", (bx0 + bx1) / 2, py + 102, 58, 900, IVORY, "mm")
        cv2.line(img, (int((bx0 + bx1) / 2), int(cy + 116)), (int((bx0 + bx1) / 2), int(py - 8)), (120, 150, 140), 2, cv2.LINE_AA)


if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "10% of 60 is 6, 5% is 3, so 15% is 9."),
                   kicker="GMAT QUANT  |  COUNTING", question=["Captain + vice-captain", "from 5: how many ways?"],
                   choices={"A": "10", "B": "20", "C": "25", "D": "60", "E": "120"}, graphic=team,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
