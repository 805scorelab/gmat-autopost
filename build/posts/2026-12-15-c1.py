"""Carousel 2026-12-15-c1, Critical Reasoning Breakdown: parking permit app (boldface roles). Verbal.
Original argument for 805 Score Lab.

Stimulus: Ashford's city council predicts that replacing paper parking permits with a phone app will cut the cost of
the permit program. After all, [B1] printing and mailing paper permits is one of the program's largest costs. But the
prediction is likely wrong. [B2] The city would have to pay a software company a yearly fee to run the app, and since
some residents do not own smartphones, the city would still need to print some paper permits.
Question: in the argument, the two portions in boldface play which of the following roles?
Answer B (the first supports a prediction that the argument questions; the second supports the argument's main
conclusion). The main conclusion is "the prediction is likely wrong". B1 is the council's reason for its prediction
("After all"), so it backs the view the author attacks; B2 is a reason the prediction is wrong, so it backs the
author's conclusion.
(A) the first is the main conclusion; the second supports it: the main conclusion is "the prediction is likely
    wrong", which is not in bold.
(C) the first supports the main conclusion; the second is that conclusion: B1 backs the council, not the author, and
    B2 is a reason, not the conclusion.
(D) the first is a prediction the argument questions; the second supports that prediction: the trap. B1 is the
    reason given for the prediction, not the prediction itself, and B2 cuts against the prediction.
(E) both support the main conclusion: B1 points the other way (lower printing costs would save money).
Only B matches both roles, so no second choice is defensible.
The city is fictional. Difficulty: our estimate, medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-15-c1"
CH = {"A": "The first is the argument's main conclusion; the second supports that conclusion.",
      "B": "The first supports a prediction that the argument questions; the second supports the argument's main conclusion.",
      "C": "The first supports the argument's main conclusion; the second is that conclusion.",
      "D": "The first is a prediction that the argument questions; the second supports that prediction.",
      "E": "Both support the argument's main conclusion."}
B = '<b style="font-weight:800;background:var(--acc);color:var(--acc-ink);padding:0 6px">'
STIM = ('<span style="font-weight:500;font-size:35px">Ashford\'s city council predicts that replacing paper parking '
        'permits with a phone app will cut the cost of the permit program. After all, '
        + B + "printing and mailing paper permits is one of the program's largest costs</b>. But the prediction is "
        "likely wrong. " + B + "The city would have to pay a software company a yearly fee to run the app</b>, and "
        "since some residents do not own smartphones, the city would still need to print some paper permits.</span>")
d = Deck("Critical Reasoning Breakdown", ground="paper")
d.add(parts.cover_v2("Two bold lines.<br>Two jobs.", "Verbal · our estimate: medium",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.sticker("Boldface", "var(--acc)", "var(--acc-ink)", -4) + "</div>"
                     + "<div>" + g.icon("book", 150, "var(--ink)") + "</div></div>"))
d.add(parts.visual_step("The argument", g.steps(["Council: the app cuts costs", "Author: likely wrong", "Bold 1 and Bold 2"]),
                        STIM))
q = parts.question_v2("<b>In the argument, the two portions in boldface play which of the following roles?</b>",
                      CH, g.sticker("Name the roles", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 30px/1.3 Inter").replace(
    "border-width:5px", "border-width:5px;flex-shrink:0")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("D", "Bold 1 = the prediction?", "No. It is the reason given FOR the prediction.",
                    "Find the conclusion first", "\"The prediction is likely wrong.\" Not in bold."))
d.add(parts.visual_step("Two sides. Sort the bold lines.",
                        g.vs("Council: app saves money", "Bold 1: printing is a big cost",
                             "Author: likely wrong", "Bold 2: yearly app fee", left_bad=True),
                        "Bold 1 backs the side the author attacks. Bold 2 backs the author."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Conclusion isn't bold"],
                                                       ["C", "Bold 1 backs the council"],
                                                       ["D", "Bold 2 cuts against it"],
                                                       ["E", "Bold 1 points the other way"]], font=40)))
d.add(parts.answer_v2("B", "Two sides", "Bold 1 backs the council's prediction. Bold 2 backs the author's \"likely wrong\"."))
d.add(parts.recap_v2("Conclusion first", "Find the main conclusion, then ask which side each bold line is on.",
                     "For it or against it?", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next boldface question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
