"""Story 2026-12-14-s1. Top: yesterday's Story answer (2026-12-13-s1, B: 0.5% of 200 = half of 1% = 1). Question:
what is the remainder when 100 is divided by 7? Original, verified in items/2026-12-14-s1.py. Answer B (2).
Built by the 3-day buffer run 11 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-14-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "1% of 200 is 2, so 0.5% is half of that: 1."),
                   question="What is the remainder when 100 is divided by 7?",
                   choices={"A": "1", "B": "2", "C": "3", "D": "4", "E": "6"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
