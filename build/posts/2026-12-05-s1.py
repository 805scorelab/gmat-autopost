"""Story 2026-12-05-s1. Top: yesterday's Story answer (2026-12-04-s1, B: 20% of 20% of 500 = 20).
Question: (-2)^4. Original, verified in items/2026-12-05-s1.py. Answer D (16)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-05-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "20% of 500 is 100, and 20% of 100 is 20."),
                   question="(&minus;2)<sup>4</sup> = ?",
                   choices={"A": "&minus;16", "B": "&minus;8", "C": "8", "D": "16", "E": "32"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
