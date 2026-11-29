"""Carousel 2026-12-01-c1, Problem of the Day: probability, two draws without replacement. Original question for
805 Score Lab.

A bag holds 3 red and 2 blue marbles. Two marbles are drawn at random, one after the other, without replacement.
What is the probability that both are red?
(A) 1/10 (B) 3/10 (C) 9/25 (D) 1/2 (E) 3/5. Answer B, verified in build/items/2026-12-01-c1.py.
Hand solution: 3/5 x 2/4 = 6/20 = 3/10.
Wrong choices: C (9/25) puts the first marble back (trap); A (1/10) is both blue; D (1/2) is the second draw alone;
E (3/5) is the first draw alone.
Difficulty: our estimate, easy to medium.
Rebuilt 29 Nov 2026 in the v2 carousel standard (same question, same id, slot and grid position 38).
"""
import sys, pathlib
from fractions import Fraction as F
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-01-c1"
assert F(3, 5) * F(2, 4) == F(3, 10) and F(3, 5) ** 2 == F(9, 25)
RED, BLUE = "#d9534f", "#3b6fd8"


def marbles(reds, blues, size=74, faded=()):
    dots = [RED] * reds + [BLUE] * blues
    return '<div style="display:flex;gap:20px;margin-top:40px">' + "".join(
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{c};'
        f'opacity:{.25 if i in faded else 1}"></div>' for i, c in enumerate(dots)) + "</div>"


CH = {"A": "1/10", "B": "3/10", "C": "9/25", "D": "1/2", "E": "3/5"}
d = Deck("Problem of the Day", ground="paper")
d.add(parts.cover_v2("Two reds.<br>No putting back.", "Quant · our estimate: easy to medium", marbles(3, 2, 96)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "A bag holds <b>3 red</b> and <b>2 blue</b> marbles. Two are drawn at random, one after the other, "
    "<b>without replacement</b>.<br><b>What is the probability that both are red?</b>", CH,
    g.pie([(0.6, RED, "3 red"), (0.4, BLUE, "2 blue")], size=200)) + "</div>")
d.add(parts.trap_v2("C", "9/25", "3/5 × 3/5 puts the first marble back.",
                    "Right way", "After draw 1: 4 left, only 2 red."))
d.add(parts.visual_step("Draw 1: red.", g.big_number("3/5", "3 red out of 5", "var(--acc)", 170) + marbles(3, 2)))
d.add(parts.visual_step("Draw 2: the bag shrank.",
                        g.big_number("2/4", "2 red out of 4", "var(--acc)", 170) + marbles(3, 2, faded=(0,)),
                        "One red is gone, and one marble from the total."))
d.add(parts.visual_step("Multiply the steps.", g.steps(["3/5 × 2/4", "= 6/20", "= <b>3/10</b>"]),
                        "Check: 3 red pairs out of 10 possible pairs."))
d.add(parts.answer_v2("B", "3/10", "Not 9/25: the second draw comes from a bag of 4."))
d.add(parts.recap_v2("Without replacement: shrink the bag", "After each draw, lower the count and the total.",
                     "3/5 × <span class=acc>2/4</span> = 3/10", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next probability question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
