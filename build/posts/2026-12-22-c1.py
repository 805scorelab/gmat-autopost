"""Carousel 2026-12-22-c1, Critical Reasoning Breakdown: self-checkout lanes (assumption). Verbal.
Original argument for 805 Score Lab. Weekly plan: Tuesday 08:00 carousel = Verbal.

Stimulus: At its Elm Street store, Pinecrest Market will replace two staffed checkout lanes with six self-checkout
machines in the same floor space. The manager concludes that shoppers will spend less time waiting to pay.
Question: the manager's conclusion depends on which of the following assumptions?
Answer B (the six machines together can serve at least as many shoppers per hour as the two staffed lanes did).
Negation test: if the six machines served FEWER shoppers per hour, queues would grow and waits would get longer,
so the conclusion falls apart. B is required.
(A) most shoppers prefer self-checkout: the trap. Preference is not speed; even shoppers who dislike the machines
    could pay faster. Negated (most prefer staffed lanes), waits can still fall. Not required.
(C) the machines cost less to run than staffed lanes: cost is not the conclusion (waiting time).
(D) other Pinecrest stores have already installed self-checkout: other stores say nothing about Elm Street waits.
(E) shoppers with large orders will keep using the remaining staffed lanes: helpful at most, not required; waits
    can fall even if they use the machines.
Only B survives the negation test, so no second choice is defensible.
Pinecrest Market and Elm Street are fictional. Difficulty: our estimate, medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-22-c1"
CH = {"A": "Most shoppers prefer self-checkout to staffed lanes.",
      "B": "The six machines together can serve at least as many shoppers per hour as the two staffed lanes did.",
      "C": "Self-checkout machines cost less to run than staffed lanes.",
      "D": "Other Pinecrest stores have already installed self-checkout.",
      "E": "Shoppers with large orders will keep using the remaining staffed lanes."}
STIM = ('<span style="font-weight:500;font-size:36px">At its Elm Street store, Pinecrest Market will replace two '
        'staffed checkout lanes with six self-checkout machines in the same floor space. The manager concludes that '
        'shoppers will spend less time waiting to pay.</span>')
d = Deck("Critical Reasoning Breakdown", ground="paper")
d.add(parts.cover_v2("Six machines.<br>Shorter lines?", "Verbal · our estimate: medium",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.sticker("Find the assumption", "var(--acc)", "var(--acc-ink)", -4) + "</div>"
                     + "<div>" + g.icon("clock", 150, "var(--ink)") + "</div></div>"))
d.add(parts.visual_step("The argument", g.steps(["2 staffed lanes out", "6 self-checkouts in", "So less waiting"]),
                        STIM))
q = parts.question_v2("<b>The manager's conclusion depends on which of the following assumptions?</b>",
                      CH, g.sticker("Assumption", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 30px/1.3 Inter").replace(
    "border-width:5px", "border-width:5px;flex-shrink:0")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("A", "Shoppers like them?", "Liking a machine is not the same as paying faster.",
                    "Use the negation test", "Flip each choice. Does the conclusion fall?"))
d.add(parts.visual_step("Negate B.",
                        g.vs("6 machines", "Serve fewer shoppers per hour", "2 staffed lanes", "Served more per hour",
                             left_bad=True),
                        "Then lines grow and waits get longer. The conclusion falls, so B is needed."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Liking is not speed"],
                                                       ["C", "Cost isn't the conclusion"],
                                                       ["D", "Other stores don't matter"],
                                                       ["E", "Helps, but not required"]], font=40)))
d.add(parts.answer_v2("B", "Enough speed", "The new lanes must handle at least as many shoppers per hour."))
d.add(parts.recap_v2("Negate to test", "An assumption is a must-have. Flip it: if the conclusion falls, you found it.",
                     "Flip it. Does it fall?", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next assumption question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
