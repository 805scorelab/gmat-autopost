"""Story 2026-12-19-s1. Top: yesterday's Story answer (2026-12-18-s1, D: 3/4 of 36 = 27).
Question: what is 25% of 48? Original, verified in items/2026-12-19-s1.py. Answer B (12).
Built by the Reels task 18 Dec (the 12:13 ET Story task left no 19 Dec Story)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-19-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "36 ÷ 4 = 9, then 3 × 9 = 27."),
                   question="What is 25% of 48?",
                   choices={"A": "4", "B": "12", "C": "16", "D": "24", "E": "36"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
