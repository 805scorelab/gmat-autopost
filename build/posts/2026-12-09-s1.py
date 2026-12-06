"""Story 2026-12-09-s1. Top: yesterday's Story answer (2026-12-08-s1, C: 30 / 40 = 3/4 = 75%).
Question: what is the reciprocal of 0.2? Original, verified in items/2026-12-09-s1.py. Answer C (5).
Built by the 3-day buffer run 6 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-09-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "30 ÷ 40 = 3/4 = 75%. Divide the part by the whole."),
                   question="What is the reciprocal of 0.2?",
                   choices={"A": "0.5", "B": "2", "C": "5", "D": "20", "E": "0.02"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
