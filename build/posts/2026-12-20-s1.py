"""Story 2026-12-20-s1. Top: yesterday's Story answer (2026-12-19-s1, B: 25% of 48 = 12).
Question: what is 99 + 99 + 99? Original, verified in items/2026-12-20-s1.py. Answer C (297).
Built by the Reels task 19 Dec (the 12:13 ET Story task left no 20 Dec Story)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-20-s1"
assert 99 * 3 == 297 == 300 - 3
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "25% is a quarter: 48 ÷ 4 = 12."),
                   question="What is 99 + 99 + 99?",
                   choices={"A": "279", "B": "287", "C": "297", "D": "299", "E": "303"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
