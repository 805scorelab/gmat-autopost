"""Story 2026-12-23-s1. Top: yesterday's Story answer (2026-12-22-s1, B: 48 / 0.5 = 48 x 2 = 96).
Question: what is 15% of 60? Original, verified in items/2026-12-23-s1.py. Answer C (9).
Built by the Reels task 22 Dec (the Story task is disabled; no 23 Dec Story was queued)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-23-s1"
assert 48 / 0.5 == 96 == 48 * 2 and 60 * 0.10 + 60 * 0.05 == 9 == 60 * 15 / 100
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "Dividing by one half doubles: 48 × 2 = 96."),
                   question="What is 15% of 60?",
                   choices={"A": "6", "B": "7.5", "C": "9", "D": "12", "E": "15"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
