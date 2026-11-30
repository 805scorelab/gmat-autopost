"""Carousel 2026-12-03-c1, Critical Reasoning Breakdown: gym fee cut, revenue up (explain the discrepancy). Verbal.
Original argument for 805 Score Lab.

Stimulus: In March, Brightwell Gym cut its monthly membership fee by 20%. From March to May, the gym's total revenue
was higher than in the same months last year, even though the number of members stayed the same.
Question: which of the following, if true, most helps to explain why the gym's revenue rose?
Answer C (since March, members have spent much more on the gym's personal training sessions and drinks than a year
earlier): the same members pay 20% less in fees, so total revenue can rise only if money comes from somewhere else;
C names that other source.
(A) Several gyms near Brightwell lowered their fees last year: about other gyms, says nothing about Brightwell's
    revenue.
(B) In a survey, most members said they liked the lower fee: an opinion, not money.
(D) Brightwell plans to raise its fee again next year: the future can't explain March to May.
(E) The number of daily visits rose after the fee cut: the trap. Members pay a monthly fee however often they come,
    so more visits alone bring in no extra money.
Only C adds revenue, so no second choice is defensible.
The 20% figure and the gym are part of the fictional stimulus, not a real statistic.
Difficulty: our estimate, easy to medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-03-c1"
CH = {"A": "Several gyms near Brightwell lowered their fees last year.",
      "B": "In a survey, most Brightwell members said they liked the lower fee.",
      "C": "Since March, members have spent much more on the gym's personal training sessions and drinks than a year earlier.",
      "D": "Brightwell plans to raise its membership fee again next year.",
      "E": "The number of daily visits to Brightwell rose after the fee cut."}
d = Deck("Critical Reasoning Breakdown", ground="forest")
d.add(parts.cover_v2("Cheaper gym.<br>More money?", "Verbal · our estimate: easy to medium",
                     g.bars([100, 80], ["Fee before", "Fee after"], highlight=1, unit="%", height=200)))
d.add(parts.visual_step("The puzzle", g.vs("Fee", "Down 20%", "Revenue", "Up", left_bad=True),
                        '<span style="font-weight:500;font-size:37px">In March, Brightwell Gym cut its monthly '
                        "membership fee by 20%. From March to May, the gym's total revenue was higher than in the same "
                        "months last year, even though the number of members stayed the same.</span>"))
q = parts.question_v2("<b>Which of the following, if true, most helps to explain why the gym's revenue rose?</b>",
                      CH, g.sticker("Explain", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 32px/1.3 Inter")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("E", "More visits", "Members pay the same monthly fee however often they come. Visits alone add no money.",
                    "Explain", "Find money that came from somewhere else."))
d.add(parts.visual_step("Do the money math.", g.steps(["Same members", "Each pays 20% less in fees",
                                                       "So fee money fell. Something else rose."])))
d.add(parts.visual_step("Test C: extra spending.",
                        g.steps(["Fee money: down", "Training and drinks money: up by more",
                                 "Total revenue: up"]),
                        "Both facts stay true. The gap is filled."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Other gyms, not Brightwell"],
                                                       ["B", "Liking is not money"],
                                                       ["D", "Next year can't explain May"],
                                                       ["E", "Visits don't pay extra"]], font=40)))
d.add(parts.answer_v2("C", "Extras", "Members spent more on training and drinks, so revenue rose despite the cheaper fee."))
d.add(parts.recap_v2("Paradox: both facts stay true", "Find the fact that lets them both be true.",
                     "Fee ↓ + extras ↑ = <span class=acc>revenue ↑</span>", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next paradox question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
