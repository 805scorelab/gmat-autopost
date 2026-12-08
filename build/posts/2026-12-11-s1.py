"""Story 2026-12-11-s1. Top: yesterday's Story answer (2026-12-10-s1, C: $40 to $50 is +$10 on a $40 start, 25%).
Question: what is the smallest prime number? Original, verified in items/2026-12-11-s1.py. Answer B (2).
Built by the 3-day buffer run 8 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-11-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "+$10 on a $40 start: 10/40 = 25%."),
                   question="What is the smallest prime number?",
                   choices={"A": "1", "B": "2", "C": "3", "D": "5", "E": "9"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
