"""Carousel 2026-12-08-c1, Critical Reasoning Breakdown: bakery loaves, percent change vs number (flaw). Verbal.
Original argument for 805 Score Lab.

Stimulus: This year, the number of sourdough loaves sold at Harbor Street Bakery rose by 50 percent, while the number
of rye loaves it sold rose by only 10 percent. So the bakery now sells more sourdough loaves than rye loaves.
Question: the reasoning is flawed because it fails to consider that...
Answer B (last year the bakery may have sold far fewer sourdough loaves than rye loaves): a percent change says
nothing about the size of the starting number. 100 sourdough -> 150, 1,000 rye -> 1,100: rye still sells more.
(A) more profit on each rye loaf: the trap. It sounds like a weakness, but the conclusion is about loaves sold,
    not profit.
(C) other bakeries' sales: the conclusion is only about this bakery's two breads.
(D) customers who buy both breads: buying both does not change either count.
(E) the rise may not continue: the conclusion is about this year, not the future.
Only B names the gap (the starting numbers), so no second choice is defensible.
The bakery is fictional. Difficulty: our estimate, easy to medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-08-c1"
assert 100 * 150 // 100 == 150 and 1000 * 110 // 100 == 1100 and 150 < 1100
CH = {"A": "the bakery may earn more profit on each rye loaf than on each sourdough loaf.",
      "B": "last year the bakery may have sold far fewer sourdough loaves than rye loaves.",
      "C": "other bakeries in town may have sold more sourdough loaves this year.",
      "D": "some customers may buy both sourdough and rye loaves.",
      "E": "the 50 percent rise in sourdough sales may not continue next year."}
d = Deck("Critical Reasoning Breakdown", ground="paper")
d.add(parts.cover_v2("+50% beats +10%.<br>Right?", "Verbal · our estimate: easy to medium",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.big_number("+50%", "sourdough", "var(--acc)", 130) + "</div>"
                     + "<div>" + g.big_number("+10%", "rye", "var(--ink)", 130) + "</div></div>"))
d.add(parts.visual_step("The argument", g.steps(["Sourdough loaves: +50%", "Rye loaves: +10%", "So: more sourdough?"]),
                        '<span style="font-weight:500;font-size:37px">This year, the number of sourdough loaves sold at '
                        "Harbor Street Bakery rose by 50 percent, while the number of rye loaves it sold rose by only "
                        "10 percent. So the bakery now sells more sourdough loaves than rye loaves.</span>"))
q = parts.question_v2("<b>The reasoning above is flawed because it fails to consider that</b>",
                      CH, g.sticker("Find the flaw", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 32px/1.3 Inter")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("A", "Profit per loaf", "Sounds like a weakness. But the claim is about loaves sold, not profit.",
                    "Loaves sold", "Attack the claim that was made."))
d.add(parts.visual_step("Try real numbers.",
                        g.table(["", "Last year", "This year"], [["Sourdough", "100", "150 (+50%)"],
                                                                ["Rye", "1,000", "1,100 (+10%)"]],
                                highlight_rows=(1,), font=40),
                        "Sourdough 100 to 150 (+50%). Rye 1,000 to 1,100 (+10%). Rye still sells more."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Profit, not loaves sold"],
                                                       ["C", "Other bakeries"],
                                                       ["D", "Doesn't change a count"],
                                                       ["E", "Next year, not now"]], font=40)))
d.add(parts.answer_v2("B", "Check the start", "A percent says how fast. It doesn't say how many."))
d.add(parts.recap_v2("Percent is not a count", "A big percent on a small base can still be small.",
                     "+50% of 100 < +10% of 1,000", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next flaw question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
