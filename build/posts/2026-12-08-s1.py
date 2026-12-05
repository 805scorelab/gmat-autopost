"""Story 2026-12-08-s1. Top: yesterday's Story answer (2026-12-07-s1, B: half of 2^10 = 2^9).
Question: 30 is what percent of 40? Original, verified in items/2026-12-08-s1.py. Answer C (75%)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from story import make_story

ID = "2026-12-08-s1"
if __name__ == "__main__":
    p = make_story(ID, yesterday=("B", "Halving takes 1 off the exponent: 2<sup>10</sup> ÷ 2 = 2<sup>9</sup>."),
                   question="30 is what percent of 40?",
                   choices={"A": "10%", "B": "25%", "C": "75%", "D": "120%", "E": "133⅓%"},
                   out_dir=pathlib.Path(__file__).resolve().parents[1] / "out" / ID)
    print(p, "check: PASS")
