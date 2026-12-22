"""Carousel 2026-12-23-c1, series Grad School: how many students are in the Tepper Full-Time MBA Class of 2027.

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 08:00 carousel = grad school.
Facts read on 22 Dec 2026 from the primary source, Carnegie Mellon Tepper School of Business, "Full-Time MBA Class
Profile", https://www.cmu.edu/tepper/programs/mba/admissions/ft-class-profile (the fetch tool served its copy
retrieved 22 Dec 2026 08:14 UTC; it is the latest class on the school's page): Full-Time MBA Class of 2027, 144
Students; International Citizens 38%; Average Age 29 (Middle 80% 25-33); 21 Countries Represented; GMAT (Focus
Edition) Average 659, Median 655, Middle 80% 595-715; Work experience Average 5.2 years, Median 5, Middle 80% 2.7-8.5.
Guess-first question: how many students? Answer A (144). Wrong choices are invented round sizes, labelled as guesses.
No rankings, no admissions promises, no school logo (name used descriptively only).
Built by the Reels task 22 Dec (the carousel task is disabled; no 23 Dec carousel was queued).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-23-c1"
SIZE, CHOICES = 144, {"A": "144", "B": "360", "C": "520", "D": "900"}
assert CHOICES["A"] == str(SIZE) and len(set(CHOICES.values())) == 4
assert 595 < 655 < 659 < 715 and 715 - 595 == 120 and 33 - 25 == 8
SRC = ('<div style="font:600 30px Inter;opacity:.75;margin-top:26px">'
       'Source: Tepper School (CMU), Full-Time MBA Class of 2027 profile</div>')

d = Deck("Grad School", ground="paper")
d.add(parts.cover_v2("Guess this MBA class size.", "Grad school · CMU Tepper Full-Time MBA, Class of 2027",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Carnegie Mellon Tepper, Full-Time MBA <b>Class of 2027</b>.<br>"
    "<b>How many students are in the class?</b>",
    CHOICES, g.people(30, cols=10, size=56), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("Just 144 students.",
                        g.big_number("144", "students in the Class of 2027") + SRC))
d.add(parts.visual_step("Small class, wide reach.",
                        g.table(["Class of 2027", ""], [["Countries", "21"],
                                                        ["International citizens", "38%"],
                                                        ["Average age", "29"],
                                                        ["Average years of work", "5.2"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.visual_step("GMAT Focus: middle 80%.",
                        g.number_line(560, 760, marks=[(595, "595"), (655, "655"), (715, "715")],
                                      points=[(655, "var(--acc)", "median")], span=(595, 715, "var(--c1)"),
                                      ticks=20) + SRC,
                        "Median 655. Average 659. The middle 80% scored 595 to 715."))
d.add(parts.visual_step("Ages: middle 80%.",
                        g.number_line(22, 36, marks=[(25, "25"), (29, "29"), (33, "33")],
                                      points=[(29, "var(--acc)", "average")], span=(25, 33, "var(--c1)"),
                                      ticks=1) + SRC,
                        "Average age 29. The middle 80% were 25 to 33."))
d.add(parts.recap_v2("144 students, 21 countries.", "A small class: 144 students, 38% international citizens, "
                     "average age 29.", "Class of 2027: <span class=acc>144</span> students", "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
