"""Carousel 2026-12-19-c1, series Grad School: which undergraduate major is largest in the Yale SOM MBA Class of 2028.

Weekly plan (docs/daily/daily-run.md 0.5): Saturday 08:00 carousel = grad school.
Facts read twice on 18 Dec 2026 from the primary source, Yale SOM "Class Profile: Class of 2028",
https://som.yale.edu/programs/mba/admissions/class-profile (the fetch tool served its copy retrieved 18 Dec 2026
07:04 UTC): Total Enrollment 333; 50 Countries Represented; Women 46%; International students 42%; Average Years of
Work Experience 5; Undergraduate majors: STEM 33%, Business 25%, Humanities & Social Sciences 23%, Economics 19%
(sums to 100, asserted below). Guess-first question: which major is the largest share? Answer STEM (33%).
Derived: Business + Economics = 44%; 100 - 25 = 75% did not major in business.
No rankings, no admissions promises, no school logo (name used descriptively only).
Built by the Reels task 18 Dec (the 12:41 ET carousel task left no 19 Dec carousel).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-19-c1"
MAJ = [("STEM", 33), ("Business", 25), ("Hum. & Soc. Sci.", 23), ("Economics", 19)]
assert sum(v for _, v in MAJ) == 100 and max(MAJ, key=lambda m: m[1])[0] == "STEM"
assert 25 + 19 == 44 and 100 - 25 == 75
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:26px">Source: Yale SOM, Class of 2028 Class Profile</div>'

d = Deck("Grad School", ground="paper")
d.add(parts.cover_v2("Top MBA major? Not business.", "Grad school · Yale SOM MBA, Class of 2028",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Yale SOM, MBA <b>Class of 2028</b>: 333 students.<br>"
    "<b>Which undergraduate major is the biggest group?</b>",
    {"A": "Business", "B": "Economics", "C": "STEM", "D": "Hum. & Soc. Sci."},
    g.people(20, cols=10, size=56), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("STEM: 33%.",
                        g.big_number("33%", "of the class majored in STEM") + SRC))
d.add(parts.visual_step("All 4 groups.",
                        g.bars([v for _, v in MAJ], [m for m, _ in MAJ], highlight=0, unit="%", height=300) + SRC,
                        "Business is 2nd at 25%. Economics is last at 19%."))
d.add(parts.visual_step("3 in 4 skipped business.",
                        g.pie([(0.75, "var(--acc)", "Other majors 75%"), (0.25, "var(--c1)", "Business 25%")]) + SRC,
                        "100% minus 25% business = 75% from other majors."))
d.add(parts.visual_step("The class in numbers.",
                        g.table(["Class of 2028", ""], [["Students", "333"],
                                                        ["Countries", "50"],
                                                        ["Women", "46%"],
                                                        ["Average years of work", "5"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.recap_v2("STEM leads. Business is 2nd.", "STEM 33%, business 25%, humanities and social sciences 23%, "
                     "economics 19%.", "STEM <span class=acc>33%</span> · Business 25%", "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
