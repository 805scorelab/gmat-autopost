"""Carousel 2026-11-30-c2, Critical Reasoning Breakdown: café loyalty app (weaken). Original argument for
805 Score Lab.

Stimulus: In March, Fernhill Café launched a loyalty app. From March to May, the average amount a customer spent per
visit was 15% higher than from December to February. The café's manager concludes that the app led customers to
spend more on each visit.
Question: which of the following, if true, most seriously weakens the manager's conclusion?
Answer C (in early March, Fernhill raised the prices of most of its drinks by about 15%): the same spending rise
has another cause that needs no change in what customers buy, so the app may have changed nothing.
(A) Some customers who use the app turn off its notifications: says nothing about spending; at most a few
    customers see fewer reminders.
(B) Fernhill's app is similar to apps used by other cafés: irrelevant to whether it changed spending here.
(D) Customers who use the app visit Fernhill more often than those who do not: about visits, not spending per
    visit; if anything it fits the app working.
(E) Most of Fernhill's customers downloaded the app in its first month: the trap. Wide adoption makes an app
    effect more possible, so it does not weaken; it slightly supports.
Only C gives an alternative cause for the same numbers, so no second choice is defensible.
The 15% figures are part of the fictional stimulus, not a real statistic.
Difficulty: our estimate, easy to medium.
Rebuilt 29 Nov 2026 in the v2 carousel standard (same question, same id, slot and grid position 36).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-11-30-c2"
CH = {"A": "Some customers who use the app have turned off its notifications.",
      "B": "Fernhill's app is similar to loyalty apps used by many other cafés.",
      "C": "In early March, Fernhill raised the prices of most of its drinks by about 15%.",
      "D": "Customers who use the app visit Fernhill more often than customers who do not.",
      "E": "Most of Fernhill's regular customers downloaded the app in its first month."}
d = Deck("Critical Reasoning Breakdown", ground="mint")
d.add(parts.cover_v2("New app.<br>Bigger bills?", "Verbal · our estimate: easy to medium",
                     g.bars([100, 115], ["Before", "After app"], highlight=1, unit="%", height=200)), ground="mint")
d.add(parts.visual_step("The argument", g.bars([100, 115], ["Dec to Feb", "Mar to May"], highlight=1, unit="%",
                                                height=170),
                        '<span style="font-weight:500;font-size:37px">In March, Fernhill Café launched a loyalty app. '
                        "From March to May, the average amount a customer spent per visit was 15% higher than from "
                        "December to February. The café's manager concludes that the app led customers to spend "
                        "more on each visit.</span>"))
q = parts.question_v2("<b>Which of the following, if true, most seriously weakens the manager's conclusion?</b>", CH,
                      g.sticker("Weaken", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 32px/1.3 Inter")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("E", "Downloads", "Lots of users makes an app effect more possible. That supports it.",
                    "Weaken", "Find another cause for the same +15%."))
d.add(parts.visual_step("Split it in two.", g.steps(["Fact: spend per visit +15%", "Claim: the app caused it",
                                                     "Gap: what else changed in March?"])))
d.add(parts.visual_step("Test C: prices up 15%.",
                        g.vs("App only?", "Needs customers to buy more.", "Prices", "Same order costs 15% more."),
                        "A rival cause fits the same numbers."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Notifications, not spending"],
                                                       ["B", "Other cafés don't matter"],
                                                       ["D", "Visits, not spend per visit"],
                                                       ["E", "Supports the app"]], font=40)))
d.add(parts.answer_v2("C", "Price", "A price rise of about 15% explains the higher spending without the app."))
d.add(parts.recap_v2("Weaken a cause: find a rival cause", "Look for something else that changed at the same time.",
                     "Price ↑ 15% → <span class=acc>spend ↑ 15%</span>", "target"))
d.add(parts.cta_v2("Save it.", "Hunt for the rival cause next time. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
