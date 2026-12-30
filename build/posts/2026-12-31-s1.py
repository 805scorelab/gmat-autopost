"""Story 2026-12-31-s1 (premium static, build/studio/story_studio.py). Top: yesterday's Story answer
(2026-12-30-s1, C: 8 x 3 = 24 and 8 - 3 = 5, so x + y = 11).
Question: how many positive divisors does 72 have? Original, verified in build/items/2026-12-31-s1.py.
Answer D (12). Trap A (6). Graphic: 72 copper cents in a 12 x 6 grid with the prompt "every way to make
equal rows?"; one arrangement is shown, so the count is not given away."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "studio"))
from story_studio import make_story, coin_grid

ID = "2026-12-31-s1"
assert sum(1 for d in range(1, 73) if 72 % d == 0) == 12

if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "8 x 3 = 24 and 8 - 3 = 5, so x + y = 11."),
                   kicker="GMAT QUANT  |  DIVISORS", question=["How many positive", "divisors does 72 have?"],
                   choices={"A": "6", "B": "8", "C": "9", "D": "12", "E": "18"},
                   graphic=coin_grid(72, "every way to make equal rows?", cols=12),
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
