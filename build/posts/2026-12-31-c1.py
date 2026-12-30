"""Carousel 2026-12-31-c1, Problem Solving: four equal powers of 2 add to one bigger power. Quant.
Original question for 805 Score Lab.

2^x + 2^x + 2^x + 2^x = 2^20. What is x?
Answer C (18), verified in build/items/2026-12-31-c1.py.
Hand solution: four equal terms are 4 x 2^x; 4 = 2^2, so the sum is 2^(x + 2) = 2^20 and x = 18.
Wrong choices: A 5 is the trap (reading the sum as 2^(4x), so 4x = 20); D 19 doubles only once (2 x 2^x);
B 16 and E 20 fit nothing. Difficulty: our estimate, medium. Built by the Studio task 30 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-31-c1"
assert 4 * 2 ** 18 == 2 ** 20 and 2 ** (4 * 5) == 2 ** 20 and 4 * 2 ** 5 != 2 ** 20

CH = {"A": 5, "B": 16, "C": 18, "D": 19, "E": 20}
ACC, C1, C2 = "var(--acc)", "var(--c1)", "var(--c2)"

d = Deck("Problem of the Day", ground="forest")
d.add(parts.cover_v2("Four of them make 2<sup>20</sup>.", "Quant · our estimate: medium",
                     g.big_number("2<sup>x</sup> + 2<sup>x</sup> + 2<sup>x</sup> + 2<sup>x</sup>", "= 2<sup>20</sup>. Find x.", ACC, 110)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>2<sup>x</sup> + 2<sup>x</sup> + 2<sup>x</sup> + 2<sup>x</sup> = 2<sup>20</sup>.</b><br>What is x?", CH,
    g.sticker("Problem Solving", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("A", 5, "Adding four copies is not raising to the 4th power. That would be 2 to the power 4x.",
                    "Right way", "Count the copies: four of the same thing is 4 times it."))
d.add(parts.visual_step("Four equal terms.",
                        g.bars([1, 1, 1, 1, 4], ["2<sup>x</sup>", "2<sup>x</sup>", "2<sup>x</sup>", "2<sup>x</sup>", "sum"], colours=[C1, C1, C1, C1, ACC], height=330),
                        "2<sup>x</sup> + 2<sup>x</sup> + 2<sup>x</sup> + 2<sup>x</sup> = <b>4 · 2<sup>x</sup></b>"))
d.add(parts.visual_step("Write 4 as a power of 2.",
                        g.steps(["4 = 2<sup>2</sup>", "2<sup>2</sup> · 2<sup>x</sup> = 2<sup>x+2</sup>", "2<sup>x+2</sup> = 2<sup>20</sup>"]),
                        "Same base, so the exponents match: x + 2 = 20."))
d.add(parts.answer_v2("C", 18, "x + 2 = 20. Check: 4 × 2<sup>18</sup> = 1,048,576 = 2<sup>20</sup>."))
d.add(parts.visual_step("Doubling twice.",
                        g.table(["terms", "sum"], [["2 copies of 2<sup>x</sup>", "2<sup>x+1</sup>"], ["4 copies of 2<sup>x</sup>", "2<sup>x+2</sup>"], ["8 copies of 2<sup>x</sup>", "2<sup>x+3</sup>"]], font=42),
                        "Each doubling of the copies adds 1 to the exponent."))
d.add(parts.recap_v2("Sums of equal powers", "n copies of a<sup>x</sup> is n · a<sup>x</sup>. Write n as a power of a, then add exponents.",
                     "4 · 2<sup>x</sup> = <span class=acc>2<sup>x+2</sup></span>", "bulb"))
d.add(parts.cta_v2("Save it.", "Use it on your next exponent question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
