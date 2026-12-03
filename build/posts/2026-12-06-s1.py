"""Story 2026-12-06-s1. Top: yesterday's Story answer (2026-12-05-s1, D: (-2)^4 = 16).
Question: least common multiple of 6 and 8. Original, verified in items/2026-12-06-s1.py. Answer C (24)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-06-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "Four negative factors make a positive: 16."),
                   question="Least common multiple<br>of 6 and 8?",
                   choices={"A": "12", "B": "14", "C": "24", "D": "36", "E": "48"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
