"""Carousel 2026-12-26-c1, Data Sufficiency drill: a fraction needs only a ratio. Data Insights.
Original question for 805 Score Lab.

A jar holds only red and blue marbles. What fraction of the marbles are red?
(1) There are 12 more blue marbles than red ones.  (2) The ratio of blue to red marbles is 5 to 3.
Answer B, verified in build/items/2026-12-26-c1.py (every jar with 1 to 79 of each colour).
Hand solution: (1) 3 red and 15 blue gives 3/18 = 1/6; 12 red and 24 blue gives 12/36 = 1/3. Not sufficient.
(2) blue 5k, red 3k, total 8k, red 3/8 whatever k is. Sufficient.
Wrong choices: A fails (two different fractions); C is the trap (the counts feel needed, the fraction is not);
D fails on (1); E misses that (2) alone works.
Difficulty: our estimate, easy to medium. Built by the Studio task 25 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fractions import Fraction as F
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-26-c1"
assert F(3, 18) == F(1, 6) and F(12, 36) == F(1, 3) and 15 - 3 == 24 - 12 == 12
assert all(F(3 * k, 8 * k) == F(3, 8) for k in range(1, 30))

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}
ACC, C1, C2 = "var(--acc)", "var(--c1)", "var(--c2)"

d = Deck("Data Sufficiency", ground="paper")
d.add(parts.cover_v2("Do you need the count?", "Data Insights · our estimate: easy to medium",
                     g.big_number("red / all = ?", "a jar of red and blue marbles", ACC, 150)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>A jar holds only red and blue marbles. What fraction are red?</b><br>"
    "(1) There are 12 more blue than red.<br>(2) Blue to red is 5 to 3.", CH,
    g.sticker("Data Sufficiency", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("C", "Both together", "It feels like you need the real number of marbles. You don't.",
                    "Right way", "A fraction only needs a ratio."))
d.add(parts.visual_step("Statement (1): 12 more blue.",
                        g.table(["Red", "Blue", "Red share"], [["3", "15", "1/6"], ["12", "24", "1/3"]], font=46),
                        "Two answers. Not sufficient."))
d.add(parts.visual_step("Statement (2): blue to red is 5 to 3.",
                        g.pie([(3 / 8, "#c0392b", "Red: 3 parts"), (5 / 8, "#2f5fb3", "Blue: 5 parts")], size=340),
                        "Every 8 marbles: 3 red. Red share 3/8."))
d.add(parts.visual_step("Scale the jar up or down.",
                        g.table(["Red", "Blue", "Red share"], [["3", "5", "3/8"], ["6", "10", "3/8"], ["30", "50", "3/8"]], font=46),
                        "Always 3/8. Sufficient."))
d.add(parts.answer_v2("B", "(2) alone", "A ratio fixes every fraction of the whole."))
d.add(parts.recap_v2("Fractions and ratios", "Asked for a fraction or a percent? A ratio is enough. Counts are extra.",
                     "5 : 3 → <span class=acc>3/8 red</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
