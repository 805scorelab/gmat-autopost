"""Prototype for the v3 benchmark standard (owner, 13 Dec 2026): every scene type and the full outro.
Question (original, verified in items/sample-weighted-avg.py): a class of 20 averages 70, a class of 30 averages 80;
the average of all 50 is 76, not 75."""
import json
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, render

beats = [
    Beat(say="One class of twenty scores seventy on average. Another class of thirty scores eighty. Is the overall average seventy-five?",
         show="One class of 20 scores 70 on average. Another class of 30 scores 80. Is the overall average *75?*",
         scene=("circles", dict(left=("Class A", "70", 150), right=("Class B", "80", 185), gap=100))),
    Beat(say="Two study partners argue about it. One says seventy-five. The other is not so sure.",
         show="Two study partners argue about it. One says *75.* The other is not so sure.",
         scene=("chat", dict(names=("Study partner", "You"), messages=[
             ("them", "It's 75. Just average 70 and 80."), ("me", "Class B is bigger though."),
             ("them", "So what?")]))),
    Beat(say="You have ten seconds. Go.", think=10,
         scene=("countdown", dict(seconds=10, delay=1.2,
                                  question=["Class A: 20 students, average 70", "Class B: 30 students, average 80",
                                            "Average of all 50?"],
                                  choices=[("A", "74"), ("B", "75"), ("C", "76"), ("D", "77"), ("E", "78")]))),
    Beat(say="The bigger class pulls harder.", show="The *bigger* class pulls harder.",
         scene=("circles", dict(left=("Class A", "70", 150), right=("Class B", "80", 185), gap=100))),
    Beat(say="Both circles slide toward eighty.", show="Both circles slide toward *80.*",
         scene=("circles", dict(left=("Class A", "70", 150), right=("Class B", "80", 185), gap=-80))),
    Beat(say="Every extra student in class B drags the average up.",
         show="Every extra student in class B drags the average *up.*",
         scene=("arrows", dict(mode="pull", lanes=[("75", "80", "right"), ("Class A", "Class B", "right")]))),
    Beat(say="Twenty times seventy, plus thirty times eighty, is three thousand eight hundred. Divide by fifty.",
         show="20 times 70, plus 30 times 80, is 3800. Divide by 50.",
         scene=("equation", dict(lines=["20 × 70 = 1400", "30 × 80 = 2400", "3800 ÷ 50 = 76"], at=[0.4, 2.0, 4.6]))),
    Beat(say="For any weighted average, multiply, add, then divide.",
         show="For any weighted average, *multiply,* *add,* then *divide.*",
         scene=("list", dict(title="Weighted average", items=["Multiply by group size", "Add the totals",
                                                               "Divide by everyone"]))),
    Beat(say="The answer is seventy-six, choice C.", show="The answer is *76,* choice C.",
         scene=("lock", dict(answer="C", label="76"))),
]

if __name__ == "__main__":
    stills = [("hook", 1.2), ("chat-typing", None), ("roll-list", None), ("zoom-through", None),
              ("outro-tap", None), ("outro-full", None)]
    res = render("prototype-v3", beats, series="Trap Answer", episode=1, ground_index=0,
                 cover_title="20 at 70. 30 at 80. Not 75.")
    print(json.dumps({k: v for k, v in res["report"].items()}, indent=1, default=float))
