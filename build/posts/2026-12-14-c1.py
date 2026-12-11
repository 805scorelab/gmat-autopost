"""Carousel 2026-12-14-c1, Problem Solving: work back from a discounted price. Quant (percent word problem; weekly
review 7 Dec moves percent problems to carousels and Stories). Original question for 805 Score Lab.
Weekly plan: Monday 08:00 carousel = Quant/DI.

After a 20% discount, a jacket costs $80. What was the original price?
(A) $64 (B) $96 (C) $100 (D) $104 (E) $120
Answer C, verified in build/items/2026-12-14-c1.py (search of whole-dollar prices).
Hand solution: after 20% off you pay 80% of the original, so 0.8 x P = 80 and P = 80 / 0.8 = 100.
Wrong choices: A takes 20% off 80 again; B is the trap, adding 20% of 80 (16) back, but the 20% came off the
original price; D and E are slips (E adds 20% of 100 to 100).
Difficulty: our estimate, easy. Built by the 3-day buffer run 11 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-14-c1"
assert 80 / 0.8 == 100 and 100 * 0.8 == 80 and 80 + 0.2 * 80 == 96 and 96 * 0.8 != 80

CH = {"A": "$64", "B": "$96", "C": "$100", "D": "$104", "E": "$120"}
ACC, C1 = "var(--acc)", "var(--c1)"

d = Deck("Problem Solving", ground="paper")
d.add(parts.cover_v2("$80 after 20% off. Before?", "Quant · our estimate: easy",
                     g.big_number("$80", "after 20% off. Original = ?", ACC, 200)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>After a 20% discount, a jacket costs $80. What was the original price?</b>", CH,
    g.sticker("Percent", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("B", "$96", "80 + 20% of 80 = 96. But the 20% came off the original price, not off $80.",
                    "Right way", "$80 is 80% of the original."))
d.add(parts.visual_step("20% off means you pay 80%.",
                        g.bars([100, 80], ["Original", "You pay"], highlight=1, unit="%", height=360),
                        "So $80 is 80% of the original."))
d.add(parts.visual_step("Work back to 100%.",
                        g.steps(["80% = $80", "10% = $8", "100% = 10 × $8 = $100"]),
                        "Original price: $100."))
d.add(parts.visual_step("Check it.",
                        g.table(["Original", "20% off", "Price"], [["$100", "−$20", "$80 ✓"], ["$96", "−$19.20", "$76.80 ✗"]],
                                highlight_rows=(0,), font=44),
                        "Only $100 lands on $80."))
d.add(parts.answer_v2("C", "$100", "Divide by what you paid: 80 ÷ 0.8 = 100."))
d.add(parts.recap_v2("Undo a discount by dividing", "After x% off, price = (100 − x)% of the original. Divide, never add back.",
                     "$80 ÷ 0.8 = <span class=acc>$100</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next percent question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
