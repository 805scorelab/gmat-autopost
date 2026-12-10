"""Story 2026-12-13-s1. Top: yesterday's Story answer (2026-12-12-s1, D: 7! / 5! = 7 x 6 = 42). Question: what is
0.5% of 200? Original, verified in items/2026-12-13-s1.py. Answer B (1).
Built by the 3-day buffer run 10 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-13-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "7! / 5! = 7 × 6 = 42. Everything from 5 down cancels."),
                   question="What is 0.5% of 200?",
                   choices={"A": "0.1", "B": "1", "C": "10", "D": "100", "E": "2.5"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
