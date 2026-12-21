"""Story 2026-12-22-s1. Top: yesterday's Story answer (2026-12-21-s1, D: 25 x 16 = 25 x 4 x 4 = 400).
Question: what is 48 / 0.5? Original, verified in items/2026-12-22-s1.py. Answer B (96).
Built by the Reels task 21 Dec (the 12:13 ET Story task left no 22 Dec Story)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-22-s1"
assert 48 / 0.5 == 96 == 48 * 2 and 25 * 16 == 400
if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "25 × 4 = 100, so 25 × 16 = 100 × 4 = 400."),
                   question="What is 48 ÷ 0.5?",
                   choices={"A": "24", "B": "96", "C": "9.6", "D": "240", "E": "480"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
