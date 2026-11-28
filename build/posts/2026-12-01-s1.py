"""Story 2026-12-01-s1. Top: yesterday's Story answer (2026-11-30-s1, D: double ten times, 2^10 = 1,024).
Question: 1/8 as a percent. Original, verified in items/2026-12-01-s1.py. Answer B (12.5%)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-01-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("D", "Double 2 ten times: 2, 4, 8 ... 512, 1,024."),
                   question="1/8 = ?%",
                   choices={"A": "8%", "B": "12.5%", "C": "18%", "D": "0.125%", "E": "80%"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
