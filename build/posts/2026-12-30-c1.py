"""Carousel 2026-12-30-c1, Data Sufficiency drill: divisible by 6 needs a 2 and a 3. Data Insights.
Original question for 805 Score Lab.

Is the positive integer n divisible by 6?
(1) n is divisible by 3.  (2) n^2 is divisible by 4.
Answer C, verified in build/items/2026-12-30-c1.py (every n from 1 to 499).
Hand solution: (1) n = 3 no, n = 6 yes. Not sufficient. (2) an odd n has an odd square, so n^2 divisible by 4
means n is even; n = 2 no, n = 6 yes. Not sufficient. Together: a factor 2 and a factor 3, so 6 divides n.
Wrong choices: A and B fail on the counterexamples 3 and 2; D fails too; E is the trap (testing n = 3 and n = 2
separately and never combining the facts).
Difficulty: our estimate, easy to medium. Built by the Studio task 29 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-30-c1"
assert 3 % 6 and not 6 % 6 and (2 * 2) % 4 == 0 and 2 % 6
assert all(n % 2 == 0 for n in range(1, 500) if (n * n) % 4 == 0)
assert all(n % 6 == 0 for n in range(1, 500) if n % 3 == 0 and (n * n) % 4 == 0)

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}
ACC, C1, C2 = "var(--acc)", "var(--c1)", "var(--c2)"

d = Deck("Data Sufficiency", ground="mint")
d.add(parts.cover_v2("Divisible by 6? Prove it.", "Data Insights · our estimate: easy to medium",
                     g.big_number("6 = 2 × 3", "two facts, one answer", ACC, 150)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>Is the positive integer n divisible by 6?</b><br>"
    "(1) n is divisible by 3.<br>(2) n² is divisible by 4.", CH,
    g.sticker("Data Sufficiency", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("E", "Not enough", "Test 3 for (1) and 2 for (2), see no, stop. You never combined them.",
                    "Right way", "Each statement gives one prime factor of 6."))
d.add(parts.visual_step("(1): n divisible by 3.",
                        g.table(["n", "÷ 3?", "÷ 6?"], [["3", "yes", "no"], ["6", "yes", "yes"]], font=46),
                        "Two answers. Not sufficient."))
d.add(parts.visual_step("(2): n² divisible by 4.",
                        g.table(["n", "n²", "n² ÷ 4?"], [["1", "1", "no"], ["2", "4", "yes"], ["3", "9", "no"], ["6", "36", "yes"]], font=42),
                        "Odd n, odd square. So n is even. n = 2 or 6: not sufficient."))
d.add(parts.visual_step("Together: a 3 and a 2.",
                        g.steps(["(1) gives a factor 3", "(2) gives a factor 2", "2 × 3 = 6 divides n"]),
                        "Always yes. Sufficient."))
d.add(parts.answer_v2("C", "Both together", "Divisible by 6 means divisible by 2 and by 3."))
d.add(parts.recap_v2("Divisibility in DS", "Split the divisor into primes. Find which statement gives each prime.",
                     "6 = <span class=acc>2 × 3</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
