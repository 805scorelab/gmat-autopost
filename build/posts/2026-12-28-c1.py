"""Carousel 2026-12-28-c1, Problem Solving: a weighted average. Quant. Original question for 805 Score Lab.

A team of 12 analysts averages 6 hours of overtime a week. 8 new hires join and average 1 hour a week.
What is the average weekly overtime of all 20 people?
Answer C (4), verified in build/items/2026-12-28-c1.py (the 20 people listed one by one).
Hand solution: totals 12 x 6 = 72 and 8 x 1 = 8; 80 / 20 = 4. Balance view: 6 and 1 are 5 apart, weights 12 : 8
= 3 : 2, so the average moves 2/5 of the gap (2 hours) from 6 toward 1: 4.
Wrong choices: B is the trap (3.5, the plain average of 6 and 1, as if the groups were equal); A 3, D 4.5, E 5 fit
no reading of the numbers. Difficulty: our estimate, easy to medium. Built by the Studio task 27 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fractions import Fraction as F
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-28-c1"
assert 12 * 6 == 72 and 8 * 1 == 8 and F(72 + 8, 20) == 4 and F(6 + 1, 2) == F(7, 2)
assert 6 - F(8, 20) * (6 - 1) == 4 and F(12, 8) == F(3, 2)

CH = {"A": "3", "B": "3.5", "C": "4", "D": "4.5", "E": "5"}
ACC, C1, C2 = "var(--acc)", "var(--c1)", "var(--c2)"

d = Deck("Problem of the Day", ground="forest")
d.add(parts.cover_v2("The average that lies", "Quant · our estimate: easy to medium",
                     g.big_number("6 h + 1 h", "two teams, one average", ACC, 170)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>12 analysts average 6 hours of overtime a week. 8 new hires average 1 hour.</b><br>"
    "What is the average for all 20?", CH,
    g.sticker("Problem Solving", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("B", "3.5", "Halfway between 6 and 1 treats both groups as the same size. They are not.",
                    "Right way", "Add the hours, then divide by the people."))
d.add(parts.visual_step("Two groups, different sizes.",
                        g.people(20, C1, cols=10, size=60, highlight=8, highlight_colour=C2),
                        "12 analysts at 6 h, 8 new hires at 1 h."))
d.add(parts.visual_step("Total the hours.",
                        g.table(["Group", "People", "Hours"], [["Analysts", "12", "12 × 6 = 72"],
                                                             ["New hires", "8", "8 × 1 = 8"],
                                                             ["All", "20", "80"]], highlight_rows=(2,), font=44),
                        "80 hours ÷ 20 people = 4."))
d.add(parts.visual_step("Check: the bigger group pulls harder.",
                        g.number_line(0, 7, marks=[],
                                      points=[(1, C2, "1 h"), (6, C1, "6 h"),
                                              (3.5, "#c0392b", "3.5", True), (4, ACC, "4")], ticks=7),
                        "12 people at 6 h outweigh 8 at 1 h: the average is 4, past the halfway 3.5."))
d.add(parts.answer_v2("C", "4", "72 + 8 = 80 hours, 80 ÷ 20 = 4."))
d.add(parts.recap_v2("Weighted averages", "Never average two averages unless the groups are the same size. Use totals.",
                     "(72 + 8) ÷ 20 → <span class=acc>4</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next averages question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
