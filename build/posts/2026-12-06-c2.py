"""Carousel 2026-12-06-c2, series Grad School: test scores in the Yale SOM MBA Class of 2028.

Weekly plan (docs/daily/daily-run.md 0.5): Sunday 18:00 carousel = grad school.
Facts read on 3 Dec 2026 from the primary source, https://som.yale.edu/programs/mba/admissions/class-profile
("Class Profile: Class of 2028", data collected at matriculation; no as-of date on the page; page metadata last
updated 3 Dec 2026): Total Enrollment 333; Average Years of Work Experience 5; 50 Countries Represented (primary and
secondary citizenship). Test scores, "80% score range" low / median / high: GMAT Focus 625 / 675 / 715;
GRE-Verbal 156 / 163 / 169; GRE-Quant 157 / 165 / 170.
Derived on the slides: an 80% range covers the middle 80% of reported scores, so the other 20% sit outside it, above
and below (the page gives no minimum or maximum). Width of the range: 715 - 625 = 90 points (docstring only).
No rankings, no admissions promises, no school logo (name used descriptively only). Demographic figures not used.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-06-c2"
LO, MED, HI = 625, 675, 715
assert LO < MED < HI and HI - LO == 90
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:26px">Source: Yale SOM, MBA Class of 2028 profile</div>'

d = Deck("Grad School", ground="mint")
d.add(parts.cover_v2("Guess Yale SOM's median GMAT.", "Grad school · Yale SOM MBA, Class of 2028",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Yale SOM MBA, <b>Class of 2028</b>.<br><b>What is the median GMAT Focus score?</b>",
    {"A": "605", "B": "645", "C": "675", "D": "705"},
    g.number_line(585, 725, marks=[(605, "A"), (645, "B"), (675, "C"), (705, "D")], ticks=20), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("675. The middle score.",
                        g.big_number("675", "median GMAT Focus", "var(--acc)", 200) + SRC))
d.add(parts.visual_step("The middle 80%: 625 to 715.",
                        g.number_line(555, 805, marks=[(625, "625"), (715, "715")],
                                      points=[(675, "var(--acc)", "675")], span=(625, 715, "var(--c1)"),
                                      ticks=50) + SRC,
                        "The other 20% of reported scores sit outside it, above and below."))
d.add(parts.visual_step("GRE takers too.",
                        g.table(["GRE, 80% range", "Low", "Median", "High"],
                                [["Verbal", "156", "163", "169"], ["Quant", "157", "165", "170"]],
                                highlight_cols=(2,), font=44) + SRC))
d.add(parts.visual_step("The class in numbers.",
                        g.table(["Class of 2028", ""], [["Students enrolled", "333"],
                                                        ["Countries represented", "50"],
                                                        ["Average years of work", "5"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.recap_v2("Median is a middle, not a minimum", "Half of reported GMAT Focus scores sit at or above it. "
                     "The 80% range shows the spread.", "625 · <span class=acc>675</span> · 715", "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
