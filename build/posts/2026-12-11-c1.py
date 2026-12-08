"""Carousel 2026-12-11-c1, Critical Reasoning Breakdown: reading hour and library checkouts (weaken). Verbal.
Original argument for 805 Score Lab.

Stimulus: This year, Orchard Hill Middle School added a daily reading hour for its 7th graders. This year's 7th
graders checked out twice as many library books as last year's 7th graders did. So the reading hour increased the
7th graders' interest in reading.
Question: which of the following, if true, most seriously weakens the argument?
Answer D (this year's 6th and 8th graders, who had no reading hour, also checked out about twice as many books as
the year before): the rise happened without the reading hour too, so something school-wide likely caused it. That is
the missing comparison group, and it cuts the link between the reading hour and the rise.
(A) several 7th graders found the reading hour too long: the trap. A few opinions don't explain the doubled
    checkouts; students can find an hour long and still read more.
(B) the reading hour replaced a study period: says where the time came from, not why checkouts rose.
(C) most books checked out were novels: the kind of book doesn't touch the cause.
(E) the school plans to extend the reading hour next year: a plan says nothing about whether it worked.
Only D gives a rival explanation for the data, so no second choice is defensible.
The school is fictional. Difficulty: our estimate, easy to medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-11-c1"
CH = {"A": "Several of this year's 7th graders said they found the reading hour too long.",
      "B": "The reading hour takes place during what used to be a free study period.",
      "C": "Most of the books checked out by this year's 7th graders were novels.",
      "D": "This year's 6th and 8th graders, with no reading hour, also checked out about twice as many books as a year earlier.",
      "E": "The school plans to add a reading hour for 8th graders next year."}
d = Deck("Critical Reasoning Breakdown", ground="paper")
d.add(parts.cover_v2("Reading hour worked.<br>Did it?", "Verbal · our estimate: easy to medium",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.big_number("x2", "books checked out", "var(--acc)", 150) + "</div>"
                     + "<div>" + g.icon("book", 150, "var(--ink)") + "</div></div>"))
d.add(parts.visual_step("The argument", g.steps(["7th graders get a reading hour", "Checkouts double", "So: more interest?"]),
                        '<span style="font-weight:500;font-size:35px">This year, Orchard Hill Middle School added a '
                        "daily reading hour for its 7th graders. This year's 7th graders checked out twice as many "
                        "library books as last year's 7th graders did. So the reading hour increased the 7th graders' "
                        "interest in reading.</span>"))
q = parts.question_v2("<b>Which of the following, if true, most seriously weakens the argument?</b>",
                      CH, g.sticker("Weaken it", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 30px/1.3 Inter").replace(
    "border-width:5px", "border-width:5px;flex-shrink:0")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("A", "Too long", "A few opinions don't explain twice the checkouts.",
                    "Rival cause", "Look for the same rise without the reading hour."))
d.add(parts.visual_step("Check the other grades.",
                        g.bars([2, 2, 2], ["6th", "7th", "8th"], highlight=1, unit="x"),
                        "Every grade about doubled. Only the 7th had a reading hour. So something school-wide did it."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "A few opinions"],
                                                       ["B", "Where the time came from"],
                                                       ["C", "What kind of book"],
                                                       ["E", "A plan, not a result"]], font=40)))
d.add(parts.answer_v2("D", "No hour, same rise", "The cause can't be the reading hour if the others doubled too."))
d.add(parts.recap_v2("Find the control group", "Did the result happen without the cause?",
                     "Same rise elsewhere = weaker claim", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next weaken question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
