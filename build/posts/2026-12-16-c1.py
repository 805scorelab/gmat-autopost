"""Carousel 2026-12-16-c1, series Grad School: how many universities the Michigan Ross Full-Time MBA Class of 2028
came from.

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 08:00 carousel = grad school.
Facts read twice on 13 Dec 2026 from the primary source, Michigan Ross "Class of 2028 Student Profile",
https://michiganross.umich.edu/graduate/full-time-mba/admissions/class-profile: Class Size 357; Countries
represented 33; International 31%; Women 38%; U.S. Military 11%; First Gen College 17%; Universities represented
213 (132 U.S., 81 international); Undergraduate Majors: Business & Economics 41%, Engineering 20%, Social Science &
Humanities 19%, Computer Science 7%, Other 13% (sums to 100, asserted below); Work experience 5.8 years average.
Guess-first question: how many different universities? Answer 213. Derived: 132 + 81 = 213; 100 - 41 = 59% not
business or economics.
Different fact from the 7 Dec Reel (Ross Class of 2027, military share). No rankings, no admissions promises,
no school logo (name used descriptively only).
Built by the 3-day buffer run 13 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-16-c1"
MAJ = [("Business & Econ.", 41), ("Engineering", 20), ("Social Sci. & Hum.", 19), ("Computer Sci.", 7), ("Other", 13)]
assert sum(v for _, v in MAJ) == 100
assert 132 + 81 == 213 and 100 - 41 == 59
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:26px">Source: Michigan Ross, Class of 2028 Student Profile</div>'

d = Deck("Grad School", ground="paper")
d.add(parts.cover_v2("357 students. How many colleges?", "Grad school · Michigan Ross MBA, Class of 2028",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Michigan Ross, Full-Time MBA <b>Class of 2028</b>: 357 students.<br>"
    "<b>How many different universities did they come from?</b>",
    {"A": "57", "B": "120", "C": "213", "D": "300"},
    g.people(20, cols=10, size=56), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("213 universities.",
                        g.big_number("213", "universities in one class") + SRC))
d.add(parts.visual_step("132 in the U.S., 81 abroad.",
                        g.bars([132, 81], ["U.S.", "International"], highlight=0, height=300) + SRC,
                        "From 33 countries; 31% of the class is international."))
d.add(parts.visual_step("Majors: not just business.",
                        g.bars([v for _, v in MAJ], [m for m, _ in MAJ], highlight=0, unit="%", height=300) + SRC,
                        "Business & economics 41%. The other 59% studied something else."))
d.add(parts.visual_step("The class in numbers.",
                        g.table(["Class of 2028", ""], [["Class size", "357"],
                                                        ["Women", "38%"],
                                                        ["First-gen college", "17%"],
                                                        ["Average years of work", "5.8"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.recap_v2("One class, 213 schools.", "357 students from 213 universities and 33 countries. "
                     "There is no single feeder path.", "U.S. <span class=acc>132</span> · Abroad 81", "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
