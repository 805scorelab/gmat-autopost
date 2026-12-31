"""Carousel 2027-01-01-c1, Critical Reasoning Breakdown: Harbor City bus screens (evaluate the argument). Verbal.
Original argument for 805 Score Lab. Weekly plan: Friday 08:00 carousel = Verbal.

Stimulus: In March, Harbor City's transit agency put real-time arrival screens at 40 of its 120 bus stops. Over the
next three months, complaints about waiting at those 40 stops fell by half. The agency concludes that screens at the
other 80 stops will cut complaints there by half as well.
Question: which of the following would be most useful to know in evaluating the agency's conclusion?
Answer A (whether waiting complaints at the 80 stops without screens also changed over the same three months).
Why: the conclusion rests on the screens causing the drop. If complaints at the unscreened stops also fell by half,
something else (season, new buses, a new timetable) explains it and the screens add little; if they stayed flat,
the screens are the likely cause. Either answer moves the argument, so A evaluates it.
(B) the cost of 80 more screens: matters for the budget, says nothing about whether complaints will fall.
(C) whether riders like the look of the screens: the trap. It is about screens and riders, but liking their look
    neither shows nor rules out that they cut waiting complaints.
(D) how many stops have benches: no link to the screens' effect.
(E) whether fares rise next year: a future event, no bearing on what caused this drop.
Harbor City and its agency are fictional. Difficulty: our estimate, medium. Built by the Studio task 31 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2027-01-01-c1"
# the variance test: an answer choice evaluates the argument only if its two possible answers push it opposite ways
EFFECT = {"A": ("weakens", "strengthens"), "B": ("none", "none"), "C": ("none", "none"),
          "D": ("none", "none"), "E": ("none", "none")}
assert [k for k, v in EFFECT.items() if v[0] != v[1]] == ["A"]

CH = {"A": "Whether waiting complaints at the 80 stops without screens also changed over the same three months.",
      "B": "How much it would cost to put screens at the other 80 stops.",
      "C": "Whether most riders at the 40 stops like the look of the screens.",
      "D": "How many of the 120 stops have shelters with benches.",
      "E": "Whether the agency plans to raise fares next year."}
STIM = ('<span style="font-weight:500;font-size:36px">In March, Harbor City\'s transit agency put real-time arrival '
        'screens at 40 of its 120 bus stops. Over the next three months, complaints about waiting at those 40 stops '
        'fell by half. The agency concludes that screens at the other 80 stops will cut complaints there by half '
        'as well.</span>')
d = Deck("Critical Reasoning Breakdown", ground="paper")
# cover picture: the complaints before and after, the second bar exactly half the first (as in the stimulus)
BARS = ('<svg viewBox="0 0 904 560" width="100%"><rect x="0" y="0" width="430" height="560" rx="28" fill="var(--soft)"/>'
        '<rect x="474" y="280" width="430" height="280" rx="28" fill="var(--acc)"/></svg>')
d.add(parts.cover_v3("Complaints halved.<br><span class=acc>Why?</span>", BARS))
d.add(parts.visual_step("The argument", g.steps(["Screens at 40 stops", "Waiting complaints there: down by half",
                                                 "So: screens at 80 more stops halve theirs"]), STIM))
q = parts.question_v2("<b>Which of the following would be most useful to know in evaluating the agency's conclusion?</b>",
                      CH, g.sticker("Evaluate", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 30px/1.3 Inter").replace(
    "border-width:5px", "border-width:5px;flex-shrink:0")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("C", "Riders like the look?", "It is about screens, but liking their look says nothing about waiting complaints.",
                    "Ask the question", "Would either answer change the conclusion?"))
d.add(parts.visual_step("Test A both ways (complaints, % of before)",
                        g.bars([50, 50, 50, 100], ["40 stops<br>with screens", "80 stops<br>if also halved",
                                                   "40 stops<br>with screens", "80 stops<br>if flat"],
                               colours=["var(--c1)", "var(--c2)", "var(--c1)", "var(--acc)"], height=330),
                        "Halved everywhere: something else did it. Flat without screens: the screens did."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["B", "Cost, not effect"],
                                                       ["C", "Looks, not waiting"],
                                                       ["D", "Benches, not screens"],
                                                       ["E", "Next year, not this drop"]], font=40)))
d.add(parts.answer_v2("A", "Check the 80", "The stops without screens are the comparison. Either answer moves the argument."))
d.add(parts.recap_v2("Evaluate", "Pick the question whose two answers push the argument opposite ways.",
                     "Yes weakens, no strengthens: <span class=acc>that is the one</span>", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next evaluate question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
