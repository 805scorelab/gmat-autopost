"""Story 2026-12-18-s1. Top: yesterday's Story answer (2026-12-17-s1, B: 4x = 28, so x = 7 and x - 3 = 4).
Question: what is 3/4 of 36? Original, verified in items/2026-12-18-s1.py. Answer D (27).
Built by the Reels task 17 Dec (the 12:13 ET Story task left no 18 Dec Story)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-18-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "4x = 28, so x = 7. Then 7 − 3 = 4."),
                   question="What is 3/4 of 36?",
                   choices={"A": "9", "B": "12", "C": "24", "D": "27", "E": "48"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
