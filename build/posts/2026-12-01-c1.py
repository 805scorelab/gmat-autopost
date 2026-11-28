"""Carousel 2026-12-01-c1, Problem of the Day: probability, two draws without replacement. Original question for
805 Score Lab.

A bag holds 3 red and 2 blue marbles. Two marbles are drawn at random, one after the other, without replacement.
What is the probability that both are red?
(A) 1/10 (B) 3/10 (C) 9/25 (D) 1/2 (E) 3/5. Answer B, verified in build/items/2026-12-01-c1.py.
Hand solution: 3/5 x 2/4 = 6/20 = 3/10.
Wrong choices: C (9/25) puts the first marble back (trap); A (1/10) is both blue; D (1/2) is the second draw alone;
E (3/5) is the first draw alone.
Difficulty: our estimate, easy to medium.
"""
import sys, pathlib
from fractions import Fraction as F
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts

ID = "2026-12-01-c1"
assert F(3, 5) * F(2, 4) == F(3, 10) and F(3, 5) ** 2 == F(9, 25)
RED, BLUE = "#d9534f", "#3b6fd8"


def marbles(reds, blues, size=74, faded=()):
    dots = [RED] * reds + [BLUE] * blues
    return '<div style="display:flex;gap:20px;margin-top:40px">' + "".join(
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{c};'
        f'opacity:{.25 if i in faded else 1}"></div>' for i, c in enumerate(dots)) + "</div>"


d = Deck("Problem of the Day", ground="paper")
d.add(parts.cover("Two reds.<br>No putting back.", "Quant · our estimate: easy to medium"))
d.add(parts.stake("The bag changes after draw 1.", "Without replacement, the second draw comes from a smaller bag. "
                  "Update both counts before you multiply." + marbles(3, 2)))
d.add(parts.question(["A bag holds <b>3 red</b> and <b>2 blue</b> marbles. Two marbles are drawn at random, one "
                      "after the other, <b>without replacement</b>.",
                      "What is the probability that both are red?"],
                     {"A": "1/10", "B": "3/10", "C": "9/25", "D": "1/2", "E": "3/5"}))
d.add(parts.solve("Draw 1: red.", ["3 red out of 5", "P = 3/5"], "5 marbles, 3 of them red." + marbles(3, 2)))
d.add(parts.solve("Draw 2: red again.", ["Now 2 red out of 4", "P = 2/4 = 1/2"],
                  "One red is gone, and so is one marble from the total." + marbles(3, 2, faded=(0,))))
d.add(parts.solve("Multiply the two steps.", ["3/5 × 2/4 = 6/20", "= <span class=acc>3/10</span>"],
                  "Check: 3 red pairs out of 10 possible pairs, also 3/10."))
d.add(parts.answer("The answer is B.", "B", "3/5 for the first red, 2/4 for the second, so 3/10."))
d.add(parts.trap("C", "9/25 puts the marble back.", "3/5 × 3/5 treats the second draw like the first. Without "
                 "replacement, the bag has 4 marbles left, 2 of them red."))
d.add(parts.recap("Without replacement: shrink the bag", "After each draw, lower the count you drew from and the "
                  "total.", "3/5 × <span class=acc>2/4</span> = 3/10"))
d.add(parts.cta("Save it.", "Use it on your next probability question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
