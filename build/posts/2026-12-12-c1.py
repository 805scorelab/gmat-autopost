"""Carousel 2026-12-12-c1, series Grad School: undergraduate majors in the Berkeley Haas Full-time MBA Class of 2028.

Weekly plan (docs/daily/daily-run.md 0.5): Saturday 08:00 carousel = grad school.
Facts read on 10 Dec 2026 from the primary source, https://mba.haas.berkeley.edu/admissions/class-profile
("Berkeley Haas Full-time MBA Class of 2028"), read twice: Students Enrolled 231; 47% Women; International 43%,
37 countries; Average work experience 5.8 years. Undergraduate Majors: Engineering 22%, Economics 16%,
Business/Commerce 16%, Social Sciences 11%, Arts/Humanities 9%, Finance 6%, Life Sciences 6%, Computer Sciences 5%,
Natural Sciences 3%, Physical Sciences/Math 3%, Other 3% (sums to 100, asserted below).
Guess-first question: which undergraduate major is #1? Answer Engineering (22%). Derived: Business/Commerce +
Finance = 22%, the same share as Engineering alone; not business or finance = 78%.
No rankings, no admissions promises, no school logo (name used descriptively only).
Built by the 3-day buffer run 10 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-12-c1"
MAJ = [("Engineering", 22), ("Economics", 16), ("Business/Commerce", 16), ("Social Sciences", 11),
       ("Arts/Humanities", 9), ("Finance", 6), ("Life Sciences", 6), ("Computer Sciences", 5),
       ("Natural Sciences", 3), ("Physical Sciences/Math", 3), ("Other", 3)]
assert sum(v for _, v in MAJ) == 100
assert max(MAJ, key=lambda x: x[1]) == ("Engineering", 22)
assert 16 + 6 == 22 and 100 - 22 == 78
TOP = [("Engin&shy;eering", 22), ("Econ", 16), ("Business", 16), ("Social Sci.", 11), ("Arts/Hum.", 9)]
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:26px">Source: Berkeley Haas, Full-time MBA Class of 2028 profile</div>'

d = Deck("Grad School", ground="paper")
d.add(parts.cover_v2("Guess Haas's #1 undergrad major.", "Grad school · Berkeley Haas MBA, Class of 2028",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("#1?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Berkeley Haas, Full-time MBA <b>Class of 2028</b>.<br><b>Which undergrad major is #1?</b>",
    {"A": "Business", "B": "Economics", "C": "Engineering", "D": "Finance"},
    g.people(20, cols=10, size=56), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("Engineering. 22% of the class.",
                        g.bars([v for _, v in TOP], [m for m, _ in TOP], highlight=0, unit="%", height=300)
                        + SRC))
d.add(parts.visual_step("Business + finance: also 22%.",
                        g.bars([22, 22], ["Engineering alone", "Business + Finance"], highlight=0, unit="%", height=260)
                        + SRC,
                        "Business/Commerce 16% plus Finance 6%."))
d.add(parts.visual_step("The class in numbers.",
                        g.table(["Class of 2028", ""], [["Students enrolled", "231"],
                                                        ["Women", "47%"],
                                                        ["International", "43%"],
                                                        ["Average years of work", "5.8"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.recap_v2("Many majors, one class.", "Engineering leads at 22%. Business and finance "
                     "majors together are also 22%; 78% studied something else.",
                     "Eng. <span class=acc>22%</span> · Econ 16% · Business 16%", "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
