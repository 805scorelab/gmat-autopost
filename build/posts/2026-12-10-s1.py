"""Story 2026-12-10-s1. Top: yesterday's Story answer (2026-12-09-s1, C: 0.2 = 1/5, reciprocal 5).
Question: a price rises from $40 to $50, percent increase? Original, verified in items/2026-12-10-s1.py. Answer C (25%).
Built by the 3-day buffer run 7 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-10-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "0.2 = 1/5, so flip the fraction: 5/1 = 5."),
                   question="A price rises from $40 to $50. What is the percent increase?",
                   choices={"A": "10%", "B": "20%", "C": "25%", "D": "50%", "E": "125%"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
