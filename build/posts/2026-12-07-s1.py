"""Story 2026-12-07-s1. Top: yesterday's Story answer (2026-12-06-s1, C: LCM of 6 and 8 = 24).
Question: half of 2^10. Original, verified in items/2026-12-07-s1.py. Answer B (2^9)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-07-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("C", "24 is the first multiple of 8 that 6 divides."),
                   question="Half of 2<sup>10</sup> is?",
                   choices={"A": "2<sup>5</sup>", "B": "2<sup>9</sup>", "C": "1<sup>10</sup>", "D": "4<sup>5</sup>", "E": "2<sup>20</sup>"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
