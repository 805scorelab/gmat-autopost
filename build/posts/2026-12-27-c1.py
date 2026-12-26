"""Carousel 2026-12-27-c1, Problem Solving: counting multiples of 4 or 6 without double counting. Quant.
Original question for 805 Score Lab. Weekly plan: Sunday 08:00 carousel = Quant/DI.

How many of the integers from 1 to 60 are divisible by 4 or by 6?
A 15, B 20, C 22, D 25, E 30. Answer B, verified in build/items/2026-12-27-c1.py (brute force over 1 to 60).
Hand solution: multiples of 4: 60 / 4 = 15; multiples of 6: 60 / 6 = 10; both = multiples of lcm(4, 6) = 12:
60 / 12 = 5. Union 15 + 10 - 5 = 20.
Wrong choices: D is the trap (15 + 10 counts 12, 24, 36, 48, 60 twice); A counts only the 4s; C has no basis;
E is the multiples of 2.
Difficulty: our estimate, medium. Built by the Studio task 26 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from math import lcm
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-27-c1"
M4 = [n for n in range(1, 61) if n % 4 == 0]
M6 = [n for n in range(1, 61) if n % 6 == 0]
BOTH = [n for n in M4 if n in M6]
assert (len(M4), len(M6), len(BOTH)) == (15, 10, 5) and lcm(4, 6) == 12 and BOTH == [12, 24, 36, 48, 60]
assert len(set(M4) | set(M6)) == 20

CH = {"A": "15", "B": "20", "C": "22", "D": "25", "E": "30"}
ACC, C1, C2 = "var(--acc)", "var(--c1)", "var(--c2)"
BAD = "#c0392b"

d = Deck("Problem of the Day", ground="mint")
d.add(parts.cover_v2("Don't count twice", "Quant · our estimate: medium",
                     g.big_number("4 or 6?", "the integers from 1 to 60", ACC, 170)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>How many of the integers from 1 to 60</b><br>"
    "are divisible by 4 or by 6?", CH,
    g.sticker("Problem Solving", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("D", "25", "15 fours plus 10 sixes is 25. But some numbers are in both lists.",
                    "Right way", "Add the lists, then remove the overlap once."))
d.add(parts.visual_step("Count each list.",
                        g.table(["Divisible by", "Count"], [["4", "60 ÷ 4 = 15"], ["6", "60 ÷ 6 = 10"]], font=46),
                        "15 + 10 = 25 counts some twice."))
d.add(parts.visual_step("Which numbers are in both?",
                        g.number_line(0, 60, marks=[(0, "0"), (30, "30"), (60, "60")],
                                      points=[(12, BAD, "12"), (24, BAD, "24", True), (36, BAD, "36"),
                                              (48, BAD, "48", True), (60, BAD, "60")], ticks=6),
                        "Multiples of 12, the LCM of 4 and 6: 5 of them."))
d.add(parts.visual_step("Add, then subtract the overlap.",
                        g.venn("by 4", "by 6", "10", "5", "5"),
                        "10 + 5 + 5 = 20."))
d.add(parts.answer_v2("B", "20", "15 + 10 − 5 = 20."))
d.add(parts.recap_v2("Either-or counting", "Count A, count B, subtract the numbers in both. Both = multiples of the LCM.",
                     "15 + 10 − 5 → <span class=acc>20</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next counting set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
