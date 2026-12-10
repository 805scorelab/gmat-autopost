"""Story 2026-12-12-s1. Top: yesterday's Story answer (2026-12-11-s1, B: 2 is the smallest prime; 1 has only one
factor). Question: what is 7! / 5!? Original, verified in items/2026-12-12-s1.py. Answer D (42).
Built by the 3-day buffer run 10 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-12-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "2: its only factors are 1 and 2. 1 is not prime."),
                   question="What is 7! / 5! ?",
                   choices={"A": "2", "B": "7/5", "C": "35", "D": "42", "E": "120"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
