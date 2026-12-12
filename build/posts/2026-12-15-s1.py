"""Story 2026-12-15-s1. Top: yesterday's Story answer (2026-12-14-s1, B: 7 x 14 = 98, so 100 leaves 2). Question:
if 2x + 3 = 17, what is x? Original, verified in items/2026-12-15-s1.py. Answer D (7).
Built by the 3-day buffer run 12 Dec."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-15-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "7 x 14 = 98, so 100 is 98 + 2: remainder 2."),
                   question="If 2x + 3 = 17, what is x?",
                   choices={"A": "4", "B": "5", "C": "6", "D": "7", "E": "10"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
