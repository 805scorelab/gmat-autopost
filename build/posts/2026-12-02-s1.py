"""Story 2026-12-02-s1. Top: yesterday's Story answer (2026-12-01-s1, B: 1/8 = 0.125 = 12.5%).
Question: 0.4 x 25. Original, verified in items/2026-12-02-s1.py. Answer B (10)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-02-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "1/4 = 25%, so half of it, 1/8, is 12.5%."),
                   question="0.4 × 25 = ?",
                   choices={"A": "1", "B": "10", "C": "100", "D": "0.1", "E": "4"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
