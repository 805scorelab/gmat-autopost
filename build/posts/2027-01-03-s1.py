"""Story 2027-01-03-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2027-01-02-s1, C: 1 < x < 7, so x = 2 to 6).
Question: n leaves remainder 3 when divided by 5 and remainder 2 when divided by 4; smallest positive n?
Original, verified in build/items/2027-01-03-s1.py. Answer C (18). Trap E (38, a solution but not the smallest).
Graphic: the same n packed two ways, rows of 5-bead tubes with 3 loose beads and rows of 4-bead tubes with 2 loose
beads; the number of full tubes is hidden behind "...", so the answer is not given away."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
import cv2
from story_studio import make_story, Ty, GOLD, COPPER, IVORY, MINT

ID = "2027-01-03-s1"
assert min(n for n in range(1, 1000) if n % 5 == 3 and n % 4 == 2) == 18


def packs(img, x0, y0, w, h):
    Ty.put(img, "the same n beads, packed two ways", x0 + w / 2, y0 + 52, 30, 800, IVORY, "mm", tag="pk_t")
    rows = [(5, 3, COPPER, "tubes of 5", 170), (4, 2, MINT, "tubes of 4", 350)]
    for size, left, col, label, yc in rows:
        yc = y0 + yc
        Ty.put(img, label, x0 + 40, yc - 62, 28, 800, col, "lm", tag=f"pk_l{size}")
        bead = 17
        tube_w = size * 2 * bead + 24
        x = x0 + 40
        for t in range(3):
            cv2.rectangle(img, (int(x), int(yc - bead - 10)), (int(x + tube_w), int(yc + bead + 10)), (150, 166, 186), 3,
                          cv2.LINE_AA)
            for b in range(size):
                cv2.circle(img, (int(x + 12 + bead + b * 2 * bead), int(yc)), bead - 2, col, -1, cv2.LINE_AA)
            x += tube_w + 18
            if t == 1:
                Ty.put(img, "...", x + 22, yc - 6, 44, 900, IVORY, "mm", tag=f"pk_d{size}")
                x += 64
        x += 20
        for b in range(left):
            cv2.circle(img, (int(x + bead + b * 2.4 * bead), int(yc)), bead - 2, GOLD, -1, cv2.LINE_AA)
            cv2.circle(img, (int(x + bead + b * 2.4 * bead), int(yc)), bead + 3, (255, 236, 190), 2, cv2.LINE_AA)
        Ty.put(img, f"{left} left over", x + left * 2.4 * bead / 2 + 6, yc + 56, 28, 900, GOLD, "mm", tag=f"pk_r{size}")
    Ty.put(img, "smallest positive n?", x0 + w / 2, y0 + 462, 32, 900, GOLD, "mm", tag="pk_q")


if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "|x - 4| < 3 means 1 < x < 7: x = 2, 3, 4, 5, 6. Five values."),
                   kicker="GMAT QUANT  |  REMAINDERS", question=["n / 5 leaves remainder 3.",
                                                              "n / 4 leaves remainder 2."],
                   choices={"A": "8", "B": "13", "C": "18", "D": "23", "E": "38"},
                   graphic=packs,
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
