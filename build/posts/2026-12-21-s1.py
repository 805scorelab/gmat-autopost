"""Story 2026-12-21-s1. Top: yesterday's Story answer (2026-12-20-s1, C: 99 + 99 + 99 = 300 - 3 = 297).
Question: what is 25 x 16? Original, verified in items/2026-12-21-s1.py. Answer D (400).
Built by the Reels task 20 Dec (the 12:13 ET Story task left no 21 Dec Story)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-21-s1"
assert 25 * 16 == 400 == 25 * 4 * 4 and 99 * 3 == 297
if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "Each 99 is 100 − 1: 300 − 3 = 297."),
                   question="What is 25 × 16?",
                   choices={"A": "300", "B": "350", "C": "375", "D": "400", "E": "425"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
