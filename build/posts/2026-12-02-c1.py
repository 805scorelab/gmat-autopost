"""Carousel 2026-12-02-c1, Data Sufficiency drill: is the integer n odd? Data Insights. Original question for
805 Score Lab.

Is the integer n odd?  (1) n^2 + n is even.  (2) n^2 + 3 is even.
Answer B, verified in build/items/2026-12-02-c1.py.
Hand solution: (1) n^2 + n = n(n + 1), two consecutive integers, one of them even, so it is even for every integer:
n = 2 and n = 3 both fit. Not sufficient. (2) n^2 + 3 even means n^2 odd, so n odd. Sufficient.
Wrong choices: A treats the always-true statement (1) as information (trap); C and E add (1) for nothing; D needs (1)
to be sufficient, which it is not.
Difficulty: our estimate, medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-02-c1"
for n in range(-50, 51):
    assert (n * n + n) % 2 == 0
    assert ((n * n + 3) % 2 == 0) == (n % 2 == 1)

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}

d = Deck("Data Sufficiency", ground="mint")
d.add(parts.cover_v2("Odd or even?<br>One clue is empty.", "Data Insights · our estimate: medium",
                     g.big_number("n = ?", "Is it odd?", "var(--acc)", 190)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>Is the integer n odd?</b><br>(1) n² + n is even.<br>(2) n² + 3 is even.<br>"
    "<span style='font-size:34px;opacity:.8'>Which statements are sufficient to answer?</span>", CH,
    g.sticker("Data Sufficiency", "var(--c1)", "#fff", -2)) + "</div>")
d.add(parts.trap_v2("A", "(1) alone", "n² + n is even for <b>every</b> integer. It rules nothing out.",
                    "Right way", "Test one odd n and one even n."))
d.add(parts.visual_step("Test statement (1).",
                        g.table(["n", "n² + n", "Even?"], [["2", "4 + 2 = 6", "Yes"], ["3", "9 + 3 = 12", "Yes"],
                                                           ["4", "16 + 4 = 20", "Yes"]], font=44),
                        "Even n and odd n both fit. Not sufficient."))
d.add(parts.visual_step("Why (1) is always even.",
                        g.steps(["n² + n = n(n + 1)", "n and n + 1 are neighbours", "One of them is even, so the "
                                 "product is even"])))
d.add(parts.visual_step("Test statement (2).",
                        g.table(["n", "n² + 3", "Even?"], [["2", "4 + 3 = 7", "No"], ["3", "9 + 3 = 12", "Yes"],
                                                           ["4", "16 + 3 = 19", "No"], ["5", "25 + 3 = 28", "Yes"]],
                                highlight_rows=(1, 3), font=44),
                        "Only odd n makes it even. Definite yes: sufficient."))
d.add(parts.answer_v2("B", "(2)", "Statement (2) alone settles it. Statement (1) is true for every integer, so it can't decide."))
d.add(parts.recap_v2("Always true = no info", "If a statement holds for every number, it can't be sufficient.",
                     "n² + n = <span class=acc>6, 12, 20 ...</span> always even", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
