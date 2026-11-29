"""Carousel 2026-11-30-c1, Problem of the Day: exponents with a hidden base (9 = 3^2). Original question for
805 Score Lab.

If 3^x · 9^y = 3^12 and x − y = 3, what is the value of x?
(A) 3 (B) 4.5 (C) 6 (D) 7.5 (E) 9. Answer C, verified in build/items/2026-11-30-c1.py.
Hand solution: 9^y = 3^(2y), so x + 2y = 12; with x − y = 3, 3y = 9, y = 3, x = 6.
Wrong choices: D (7.5) treats 9^y as 3^y (trap); B (4.5) is y in that trap system; A (3) is y; E (9) is x + y.
Difficulty: our estimate, medium.
Rebuilt 29 Nov 2026 in the v2 carousel standard (same question, same id, slot and grid position 34).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-11-30-c1"
assert 3 ** 6 * 9 ** 3 == 3 ** 12 and 6 - 3 == 3
CH = {"A": "3", "B": "4.5", "C": "6", "D": "7.5", "E": "9"}
d = Deck("Problem of the Day", ground="forest")
d.add(parts.cover_v2("Two bases.<br>One hides.", "Quant · our estimate: medium",
                     g.big_number("3<sup>x</sup> · 9<sup>y</sup>", "= 3<sup>12</sup>", "var(--acc)", 150)), ground="forest")
d.add('<div style="margin:auto 0">' + parts.question_v2("If <b>3<sup>x</sup> · 9<sup>y</sup> = 3<sup>12</sup></b> and <b>x − y = 3</b>,<br>"
                        "<b>what is the value of x?</b>", CH,
                        g.sticker("2 equations, 2 unknowns", "var(--c1)", "#fff", -2)) + "</div>")
d.add(parts.trap_v2("D", "7.5", "Reads 9<sup>y</sup> as 3<sup>y</sup>, so x + y = 12.",
                    "Right way", "9<sup>y</sup> = 3<sup>2y</sup>, so x + 2y = 12."))
d.add(parts.visual_step("Rewrite 9 as a power of 3.",
                        g.table(["Number", "Power of 3"], [["3", "3<sup>1</sup>"], ["9", "3<sup>2</sup>"],
                                                           ["27", "3<sup>3</sup>"]], highlight_rows=(1,), font=48),
                        "So 9<sup>y</sup> = 3<sup>2y</sup> and the left side is 3<sup>x + 2y</sup>."))
d.add(parts.visual_step("Match the exponents.", g.steps(["x + 2y = 12", "x − y = 3"]),
                        "Same base on both sides, so the exponents are equal."))
d.add(parts.visual_step("Subtract the equations.",
                        g.bars([6, 3], ["x", "y"], highlight=0, height=300),
                        "3y = 9, so y = 3 and x = 3 + 3 = <b>6</b>."))
d.add(parts.answer_v2("C", 6, "Check: 3<sup>6</sup> · 9<sup>3</sup> = 3<sup>6</sup> · 3<sup>6</sup> = 3<sup>12</sup>."))
d.add(parts.recap_v2("One base, then equate", "Rewrite 4, 8, 9, 25, 27 as powers of 2, 3 or 5 first.",
                     "9<sup>y</sup> = 3<sup><span class=acc>2y</span></sup>", "bulb"))
d.add(parts.cta_v2("Save it.", "Rewrite to one base next time. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
