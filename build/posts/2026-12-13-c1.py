"""Carousel 2026-12-13-c1, Data Sufficiency drill: the average of x, y and z. Data Insights. Original question for
805 Score Lab. Weekly plan: Sunday 08:00 carousel = Quant/DI.

What is the average (arithmetic mean) of x, y and z?
(1) x + y + z = 24.  (2) x + z = 2y.
Answer A, verified in build/items/2026-12-13-c1.py (DS worlds x, y, z from -6 to 12).
Hand solution: (1) average = sum / 3 = 24 / 3 = 8. Sufficient. (2) the sum is 2y + y = 3y, so the average is y, but
y is unknown: 1, 1, 1 gives 1; 2, 4, 6 gives 4. Not sufficient.
Wrong choices: B and D need (2) to give a number, it gives only "the average is y"; C wastes (2), (1) already
answers; E ignores that a sum fixes an average.
Trap: D, reading "the average is y" as an answer.
Difficulty: our estimate, easy to medium. Built by the 3-day buffer run 10 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-13-c1"
assert 24 / 3 == 8
assert sum((1, 1, 1)) / 3 == 1 and 1 + 1 == 2 * 1 and sum((2, 4, 6)) / 3 == 4 and 2 + 6 == 2 * 4
assert (7 + 9) == 2 * 8 and sum((7, 8, 9)) == 24

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}
ACC, C1, RED = "var(--acc)", "var(--c1)", "#d64545"

d = Deck("Data Sufficiency", ground="paper")
d.add(parts.cover_v2("Is a letter an answer?", "Data Insights · our estimate: easy to medium",
                     g.big_number("(x+y+z) ÷ 3", "Average = ?", ACC, 150)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>What is the average (arithmetic mean) of x, y and z?</b><br>"
    "(1) x + y + z = 24<br>(2) x + z = 2y<br>"
    "<span style='font-size:34px;opacity:.8'>Which statements are sufficient to answer?</span>", CH,
    g.sticker("Data Sufficiency", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("D", "Each alone", "(2) shows the average equals y. But y is still unknown, so (2) gives no number.",
                    "Right way", "Ask: do I get one number?"))
d.add(parts.visual_step("Statement (1): the sum is 24.",
                        g.steps(["x + y + z = 24", "Average = 24 ÷ 3", "= 8"]),
                        "One number. Sufficient."))
d.add(parts.visual_step("Statement (2): x + z = 2y.",
                        g.steps(["Sum = (x + z) + y", "= 2y + y = 3y", "Average = 3y ÷ 3 = y"]),
                        "The average is y. But what is y?"))
d.add(parts.visual_step("Test two cases for (2).",
                        g.table(["x, y, z", "x + z = 2y?", "Average"], [["1, 1, 1", "2 = 2 ✓", "1"],
                                                                      ["2, 4, 6", "8 = 8 ✓", "4"]],
                                highlight_cols=(2,), font=44),
                        "Two averages. Not sufficient."))
d.add(parts.answer_v2("A", "(1) alone", "A sum fixes the average. (2) only says the average is y."))
d.add(parts.recap_v2("Sum known = average known", "Average = sum ÷ count. If a statement gives the sum, you are done.",
                     "x + y + z = 24 → average <span class=acc>8</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
