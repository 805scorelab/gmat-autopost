"""Carousel 2026-12-20-c1, Data Sufficiency drill: find a + b from a product and a difference. Data Insights.
Original question for 805 Score Lab. Weekly plan: Sunday 08:00 carousel = Quant/DI.

a and b are positive integers. What is the value of a + b?
(1) ab = 12.  (2) a - b = 1.
Answer C, verified in build/items/2026-12-20-c1.py (all pairs up to 59).
Hand solution: (1) (1,12), (2,6), (3,4) and reversed: a + b = 13, 8 or 7. Not sufficient.
(2) (2,1), (3,2), (4,3), ...: a + b = 3, 5, 7, ... Not sufficient.
Together: product 12 and difference 1 leaves only (4, 3): a + b = 7. Sufficient.
Wrong choices: A is the trap (3 x 4 comes to mind first, but 1 x 12 and 2 x 6 also work); B gives endless pairs;
D needs each statement alone to work; E stops before testing the statements together.
Difficulty: our estimate, easy to medium. Built by the Reels task 19 Dec (the 12:41 ET carousel task left no
20 Dec carousel).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-20-c1"
P1 = [(a, b) for a in range(1, 13) for b in range(1, 13) if a * b == 12]
assert sorted({a + b for a, b in P1}) == [7, 8, 13]
P2 = [(a, a - 1) for a in range(2, 8)]
assert [a + b for a, b in P2] == [3, 5, 7, 9, 11, 13]
assert [(a, b) for a, b in P1 if a - b == 1] == [(4, 3)]

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}
ACC, C1 = "var(--acc)", "var(--c1)"

d = Deck("Data Sufficiency", ground="paper")
d.add(parts.cover_v2("Is 3 × 4 the only pair?", "Data Insights · our estimate: easy to medium",
                     g.big_number("a + b = ?", "a and b: positive integers", ACC, 170)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>a and b are positive integers. What is the value of a + b?</b><br>"
    "(1) ab = 12<br>(2) a − b = 1", CH,
    g.sticker("Data Sufficiency", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("A", "(1) alone", "3×4 = 12 comes to mind first. But 1×12 and 2×6 work too.",
                    "Right way", "List every pair before you decide."))
d.add(parts.visual_step("Statement (1): ab = 12.",
                        g.table(["a × b", "a + b"], [["1 × 12", "13"], ["2 × 6", "8"], ["3 × 4", "7"]], font=46),
                        "3 different sums. Not sufficient."))
d.add(parts.visual_step("Statement (2): a − b = 1.",
                        g.table(["a, b", "a + b"], [["2, 1", "3"], ["3, 2", "5"], ["4, 3", "7"]], font=46),
                        "It never stops. Not sufficient."))
d.add(parts.visual_step("Together: product 12, gap 1.",
                        g.steps(["Pairs for 12: 1 & 12, 2 & 6, 3 & 4", "Gap of 1: only 3 & 4", "a = 4, b = 3 → 7"]),
                        "One answer. Sufficient."))
d.add(parts.answer_v2("C", "Both together", "Only 4 and 3 multiply to 12 and differ by 1."))
d.add(parts.recap_v2("List every pair", "A product alone rarely fixes a sum. Write all the factor pairs, then test the other clue.",
                     "12 = 1×12 = 2×6 = 3×4 → <span class=acc>7</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
