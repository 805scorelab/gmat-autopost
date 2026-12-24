"""Carousel 2026-12-25-c1, Critical Reasoning Breakdown: bike lanes on Harbor Road (weaken). Verbal.
Original argument for 805 Score Lab. Weekly plan: Friday 08:00 carousel = Verbal.

Stimulus: Last year the town of Linden painted protected bike lanes along Harbor Road. In the following twelve
months, cycling injuries on Harbor Road fell by 30 percent. The town council concludes that the lanes made cycling
on Harbor Road safer.
Question: which of the following, if true, most seriously weakens the council's conclusion?
Answer C (in those twelve months the number of bike trips on Harbor Road fell by more than half).
Why: injuries are a count; safety is a rate. Injuries x 0.7 over trips x (less than 0.5) means injuries per trip
rose by more than 40 percent (0.7 / 0.5 = 1.4). Fewer injuries came from fewer riders, not safer riding.
(A) riders surveyed said they felt safer: the trap. A feeling is not an injury rate; it does not touch the gap.
(B) other towns reported fewer injuries after adding lanes: if anything it supports the council.
(D) the lanes cost less than budgeted: cost is not safety.
(E) car traffic on Harbor Road stayed about the same: it removes one other explanation (less traffic), so it
    slightly supports the council.
Only C attacks the link between fewer injuries and safer cycling; no second choice weakens.
Linden and Harbor Road are fictional. Difficulty: our estimate, medium. Built by the Studio task 24 Dec.
"""
import sys, pathlib
from fractions import Fraction as F
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-25-c1"
# example on slide 5: 1,000 trips and 10 injuries before; 500 trips (half) and 7 injuries (-30%) after
before = F(10, 1000) * 1000
after = F(7, 500) * 1000
assert before == 10 and after == 14 and F(7, 10) / F(1, 2) == F(7, 5)

CH = {"A": "Riders surveyed on Harbor Road said they felt safer in the new lanes.",
      "B": "Several other towns reported fewer cycling injuries after adding bike lanes.",
      "C": "In those twelve months, the number of bike trips on Harbor Road fell by more than half.",
      "D": "The lanes cost less to build than the council had budgeted.",
      "E": "Car traffic on Harbor Road stayed about the same after the lanes opened."}
STIM = ('<span style="font-weight:500;font-size:36px">Last year the town of Linden painted protected bike lanes along '
        'Harbor Road. In the following twelve months, cycling injuries on Harbor Road fell by 30 percent. The town '
        'council concludes that the lanes made cycling on Harbor Road safer.</span>')
d = Deck("Critical Reasoning Breakdown", ground="forest")
d.add(parts.cover_v2("Fewer injuries.<br>Safer roads?", "Verbal · our estimate: medium",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.sticker("Weaken it", "var(--acc)", "var(--acc-ink)", -4) + "</div>"
                     + "<div>" + g.big_number("−30%", "injuries", "var(--acc)", 150) + "</div></div>"))
d.add(parts.visual_step("The argument", g.steps(["Bike lanes painted", "Injuries down 30%", "So cycling is safer"]),
                        STIM))
q = parts.question_v2("<b>Which of the following, if true, most seriously weakens the council's conclusion?</b>",
                      CH, g.sticker("Weaken", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 30px/1.3 Inter").replace(
    "border-width:5px", "border-width:5px;flex-shrink:0")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("A", "Riders feel safer?", "A feeling is not an injury rate. It leaves the gap untouched.",
                    "Find the gap", "Injuries are a count. Safety is a rate."))
d.add(parts.visual_step("Injuries per 1,000 trips",
                        g.bars([10, 14], ["Before", "After"], highlight=1, height=360),
                        "Example: 1,000 trips, 10 injuries. Then half the trips, 7 injuries. The rate goes up."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "A feeling, not a rate"],
                                                       ["B", "Other towns: supports"],
                                                       ["D", "Cost isn't safety"],
                                                       ["E", "Rules out traffic: supports"]], font=40)))
d.add(parts.answer_v2("C", "Fewer riders", "Injuries fell because trips fell by more than half, not because riding got safer."))
d.add(parts.recap_v2("Count vs rate", "When a count falls, ask whether the total fell too. Safety lives in the rate.",
                     "Injuries ÷ trips, <span class=acc>not injuries alone</span>", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next weaken question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
