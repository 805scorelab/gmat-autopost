"""Carousel 2026-12-21-c1, Data Sufficiency drill: the sign of a product. Data Insights.
Original question for 805 Score Lab. Weekly plan: Monday 08:00 carousel = Quant/DI.

x and y are nonzero numbers. Is xy > 0?
(1) x > 0.  (2) x/y > 0.
Answer B, verified in build/items/2026-12-21-c1.py (every pair of nonzero halves and thirds from -12 to 12).
Hand solution: (1) x = 2, y = 3 gives 6 (yes); x = 2, y = -3 gives -6 (no). Not sufficient.
(2) A positive quotient means x and y share a sign, and so does the product: always yes. Sufficient.
Wrong choices: A says nothing about y; C is the trap (adding (1) when (2) already decides); D fails on (1);
E misses that (2) alone works.
Difficulty: our estimate, easy to medium. Built by the Reels task 20 Dec (the 12:41 ET carousel task left no
21 Dec carousel).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-21-c1"
assert 2 * 3 > 0 and 2 * -3 < 0                           # (1) gives both answers
for x, y in [(2, 3), (-2, -3), (1, 5), (-4, -1)]:          # (2): same sign -> positive product
    assert x / y > 0 and x * y > 0
for x, y in [(2, -3), (-2, 3)]:
    assert x / y < 0 and x * y < 0

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}
ACC, C1 = "var(--acc)", "var(--c1)"

d = Deck("Data Sufficiency", ground="paper")
d.add(parts.cover_v2("Do you need both clues?", "Data Insights · our estimate: easy to medium",
                     g.big_number("xy > 0 ?", "x and y: nonzero numbers", ACC, 170)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>x and y are nonzero numbers. Is xy &gt; 0?</b><br>"
    "(1) x &gt; 0<br>(2) x/y &gt; 0", CH,
    g.sticker("Data Sufficiency", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("C", "Both together", "Statement (1) feels needed to pin down x. It is not.",
                    "Right way", "Test each statement alone first."))
d.add(parts.visual_step("Statement (1): x &gt; 0.",
                        g.table(["x, y", "xy", "xy &gt; 0?"], [["2, 3", "6", "Yes"], ["2, −3", "−6", "No"]], font=46),
                        "Yes and no. Not sufficient."))
d.add(parts.visual_step("Statement (2): x/y &gt; 0.",
                        g.table(["Signs", "x/y", "xy"], [["+ and +", "+", "+"], ["− and −", "+", "+"]], font=46),
                        "Same sign, so xy &gt; 0. Sufficient."))
d.add(parts.visual_step("Why it works.",
                        g.steps(["x/y and xy follow the same sign rule", "Positive quotient: same signs", "Same signs: positive product"]),
                        "(2) answers it alone."))
d.add(parts.answer_v2("B", "(2) alone", "A positive quotient means a positive product."))
d.add(parts.recap_v2("Quotient and product", "x/y and xy always share a sign. Know one, you know the other.",
                     "x/y &gt; 0 → <span class=acc>xy &gt; 0</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
