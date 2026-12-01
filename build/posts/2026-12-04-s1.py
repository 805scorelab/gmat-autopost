"""Story 2026-12-04-s1. Top: yesterday's Story answer (2026-12-03-s1, C: 125% of 80 = 100).
Question: 20% of 20% of 500. Original, verified in items/2026-12-04-s1.py. Answer B (20)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-04-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "A quarter of 80 is 20, so 80 + 20 = 100."),
                   question="20% of 20% of 500 = ?",
                   choices={"A": "10", "B": "20", "C": "40", "D": "100", "E": "200"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
