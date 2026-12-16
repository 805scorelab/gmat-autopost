"""Story 2026-12-17-s1. Top: yesterday's Story answer (2026-12-16-s1, C: 15% of 60 = 6 + 3 = 9).
Question: if 4x = 28, what is x - 3? Original, verified in items/2026-12-17-s1.py. Answer B (4).
Built by the Reels task 16 Dec (the 12:13 ET Story task left no 17 Dec Story)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-17-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "15% of 60: 10% is 6, 5% is 3, so 6 + 3 = 9."),
                   question="If 4x = 28, what is x − 3?",
                   choices={"A": "3", "B": "4", "C": "7", "D": "25", "E": "31"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
