"""Carousel 2026-12-18-c1, Critical Reasoning Breakdown: optional study class (flaw). Verbal.
Original argument for 805 Score Lab.

Stimulus: At Fernbrook High, students who take the optional evening math class score higher on the final math exam
than students who do not. So the school should make the class required for everyone: then every student's final
exam score will rise.
Question: the reasoning in the argument is most vulnerable to criticism on the grounds that it
Answer C (overlooks that students who choose an optional class may differ from those who do not in ways that affect
their scores). The argument moves from "class takers score higher" to "the class causes higher scores" for everyone,
but the takers chose the class themselves: they may be more motivated or already stronger.
(A) presumes the final exam is the only measure of math skill: the argument is only about exam scores, and needs no
    claim about other measures.
(B) relies on the opinions of the teachers who run the class: no one's opinion is cited.
(D) fails to say how many students take the class: the trap. A head count would not fix the gap between "takers
    score higher" and "the class raises scores"; the reasoning fails at any number.
(E) treats a required class as if it would cost the school nothing: cost is not part of a conclusion about scores.
Only C names the gap in the reasoning, so no second choice is defensible.
The school is fictional. Difficulty: our estimate, medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-18-c1"
CH = {"A": "presumes that the final exam is the only measure of math skill",
      "B": "relies on the opinions of the teachers who run the class",
      "C": "overlooks that students who choose an optional class may differ from those who do not in ways that affect their scores",
      "D": "fails to say how many students take the class",
      "E": "treats a required class as if it would cost the school nothing"}
STIM = ('<span style="font-weight:500;font-size:36px">At Fernbrook High, students who take the optional evening '
        'math class score higher on the final math exam than students who do not. So the school should make the '
        'class required for everyone: then every student\'s final exam score will rise.</span>')
d = Deck("Critical Reasoning Breakdown", ground="paper")
d.add(parts.cover_v2("Higher scores.<br>Wrong conclusion.", "Verbal · our estimate: medium",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.sticker("Find the flaw", "var(--acc)", "var(--acc-ink)", -4) + "</div>"
                     + "<div>" + g.icon("book", 150, "var(--ink)") + "</div></div>"))
d.add(parts.visual_step("The argument", g.steps(["Class takers score higher", "So require the class", "Everyone's score rises"]),
                        STIM))
q = parts.question_v2("<b>The reasoning in the argument is most vulnerable to criticism on the grounds that it</b>",
                      CH, g.sticker("Name the flaw", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 30px/1.3 Inter").replace(
    "border-width:5px", "border-width:5px;flex-shrink:0")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("D", "Need a head count?", "No. At any number, higher scores don't prove the class caused them.",
                    "Ask who chose it", "Takers picked the class themselves."))
d.add(parts.visual_step("Who signs up for an optional class?",
                        g.vs("Everyone else", "Did not choose it. Not the same group.",
                             "Chose the class", "Maybe more motivated, already stronger", left_bad=True),
                        "The gap in scores may come from who chose, not from the class."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Only exam scores matter here"],
                                                       ["B", "No opinions are cited"],
                                                       ["D", "Numbers won't fix the gap"],
                                                       ["E", "Cost isn't the conclusion"]], font=40)))
d.add(parts.answer_v2("C", "Self-chosen", "The takers may differ from everyone else, so the class may not be the cause."))
d.add(parts.recap_v2("Chosen is not caused", "When a group picks itself, ask how it differs before you credit the program.",
                     "Who chose it?", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next flaw question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
