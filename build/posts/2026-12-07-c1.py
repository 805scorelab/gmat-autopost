"""Carousel 2026-12-07-c1, Data Sufficiency drill: remainder when n is divided by 6. Data Insights. Original question
for 805 Score Lab.

n is a positive integer. What is the remainder when n is divided by 6?
(1) When n is divided by 3, the remainder is 2.  (2) n is even.
Answer C, verified in build/items/2026-12-07-c1.py (DS worlds n = 1 to 720).
Hand solution: (1) n = 2, 5, 8, 11: remainders by 6 are 2, 5, 2, 5. Not sufficient. (2) n = 2, 4, 6: remainders
2, 4, 0. Not sufficient. Together: the numbers that leave 2 by 3 alternate even, odd; the even ones are 2, 8, 14, 20,
each 2 more than a multiple of 6. Remainder 2 always. Sufficient.
Wrong choices: A and B each allow two or three remainders; D needs one of them alone; E (trap) assumes two partial
clues cannot settle a remainder by 6.
Difficulty: our estimate, medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-07-c1"
S1 = [n for n in range(1, 721) if n % 3 == 2]
assert {n % 6 for n in S1} == {2, 5}
assert {n % 6 for n in range(1, 721) if n % 2 == 0} == {0, 2, 4}
assert {n % 6 for n in S1 if n % 2 == 0} == {2}
assert [n for n in S1 if n % 2 == 0][:4] == [2, 8, 14, 20]

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}
ACC, C1, RED = "var(--acc)", "var(--c1)", "#d64545"

d = Deck("Data Sufficiency", ground="paper")
d.add(parts.cover_v2("Two weak clues.<br>One answer?", "Data Insights · our estimate: medium",
                     g.big_number("n ÷ 6", "Remainder = ?", ACC, 190)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>n is a positive integer. What is the remainder when n is divided by 6?</b><br>"
    "(1) When n is divided by 3, the remainder is 2.<br>(2) n is even.<br>"
    "<span style='font-size:34px;opacity:.8'>Which statements are sufficient to answer?</span>", CH,
    g.sticker("Data Sufficiency", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("E", "Not enough", "Each clue alone fails, so it is easy to give up. Together they <b>do</b> settle it.",
                    "Right way", "List the numbers that pass both clues."))
d.add(parts.visual_step("Statement (1): remainder 2 by 3.",
                        g.number_line(0, 12, marks=[(v, str(v)) for v in (0, 6, 12)], ticks=1,
                                      points=[(2, ACC, "2"), (5, RED, "5"), (8, ACC, "2"), (11, RED, "5")]),
                        "n = 2, 5, 8, 11. Remainders by 6: 2, 5, 2, 5. Not sufficient."))
d.add(parts.visual_step("Statement (2): n is even.",
                        g.table(["n", "2", "4", "6"], [["Remainder by 6", "2", "4", "0"]], font=46),
                        "Three different remainders. Not sufficient."))
d.add(parts.visual_step("Together: keep the even ones.",
                        g.table(["n from (1)", "2", "5", "8", "11", "14"], [["Even?", "Yes", "No", "Yes", "No", "Yes"]],
                                highlight_cols=(1, 3, 5), font=42),
                        "2, 8, 14, 20 ... each is 2 more than a multiple of 6."))
d.add(parts.visual_step("Why it always works.",
                        g.steps(["Remainder 2 by 3: n = 3k + 2", "Even too: k must be even, k = 2m",
                                 "n = 6m + 2, remainder 2"])))
d.add(parts.answer_v2("C", "Both", "Each statement alone allows several remainders. Together the remainder is always 2."))
d.add(parts.recap_v2("Combine, then list", "When each clue fails alone, list the numbers that pass both.",
                     "2, 8, 14, 20 → remainder <span class=acc>2</span> by 6", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
