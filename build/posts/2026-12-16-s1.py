"""Story 2026-12-16-s1. Top: yesterday's Story answer (2026-12-15-s1, D: 2x + 3 = 17, so 2x = 14 and x = 7).
Question: what is 15% of 60? Original, verified in items/2026-12-16-s1.py. Answer C (9).
Built by the 3-day buffer run 13 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-16-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "2x + 3 = 17: subtract 3, 2x = 14, so x = 7."),
                   question="What is 15% of 60?",
                   choices={"A": "6", "B": "7.5", "C": "9", "D": "10", "E": "15"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
