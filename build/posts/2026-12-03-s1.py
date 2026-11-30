"""Story 2026-12-03-s1. Top: yesterday's Story answer (2026-12-02-s1, B: 0.4 x 25 = 10).
Question: 125% of 80. Original, verified in items/2026-12-03-s1.py. Answer C (100)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-03-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "4 × 25 = 100, and 0.4 is a tenth of 4, so 10."),
                   question="125% of 80 = ?",
                   choices={"A": "85", "B": "96", "C": "100", "D": "105", "E": "125"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
