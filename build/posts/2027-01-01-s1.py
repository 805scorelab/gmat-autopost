"""Story 2027-01-01-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-31-s1, D: 72 = 2^3 x 3^2, so (3 + 1)(2 + 1) = 12 divisors).
Question: positive integers x and y with 3x + 2y = 17: how many pairs? Original, verified in
build/items/2027-01-01-s1.py. Answer B (3). Trap C (4). Graphic: 17 copper cents with the prompt
"split into 3s and 2s?"; no split is shown, so the count is not given away."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
from story_studio import make_story, coin_grid

ID = "2027-01-01-s1"
assert sum(1 for x in range(1, 18) for y in range(1, 18) if 3 * x + 2 * y == 17) == 3

if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "72 = 2^3 x 3^2, so (3 + 1)(2 + 1) = 12 divisors."),
                   kicker="GMAT QUANT  |  INTEGER PAIRS", question=["3x + 2y = 17 for positive", "integers. How many (x, y)?"],
                   choices={"A": "2", "B": "3", "C": "4", "D": "5", "E": "8"},
                   graphic=coin_grid(17, "split into 3s and 2s?", cols=6),
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
