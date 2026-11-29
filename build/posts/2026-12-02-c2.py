"""Carousel 2026-12-02-c2, series Grad School: undergrad majors in Harvard Business School's MBA Class of 2028.

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 18:00 carousel = grad school.
Facts read on 29 Nov 2026 from the primary source, https://www.hbs.edu/mba/admissions/class-profile (Class of 2028):
906 students; 7,682 applications received in the 2025-2026 academic year; 293 universities represented; 67 countries
represented; undergraduate majors: Business / Commerce 26%, Engineering 23%, Economics 18%, Math / Physical Sciences
18%, Social Sciences 10%, Arts / Humanities 5% (these six sum to 100%). Derived on the slides: 100 - 26 = 74% did not
major in business / commerce. No rankings, no admissions advice beyond what the numbers show, no school logo (name
used descriptively only).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-02-c2"
MAJORS = [("Busi&shy;ness", 26), ("Engin&shy;eering", 23), ("Econ&shy;omics", 18), ("Math, phys. sci.", 18),
          ("Social sci.", 10), ("Arts, human.", 5)]
assert sum(v for _, v in MAJORS) == 100 and MAJORS[0][1] == max(v for _, v in MAJORS)
assert 100 - 26 == 74
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:26px">Source: Harvard Business School, MBA Class of 2028 profile</div>'

d = Deck("Grad School", ground="paper")
d.add(parts.cover_v2("Guess HBS's most common major.", "Grad school · Harvard MBA, Class of 2028",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Harvard Business School, MBA <b>Class of 2028</b>.<br><b>Which undergrad major is most common?</b>",
    {"A": "Business", "B": "Engineering", "C": "Economics", "D": "Arts / Humanities"},
    g.people(20, cols=10, size=56), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("Business. But only 26%.",
                        g.bars([v for _, v in MAJORS], [m for m, _ in MAJORS], highlight=0, unit="%", height=300)
                        + SRC))
d.add(parts.visual_step("74% did not study business.",
                        g.pie([(0.26, "var(--acc)", "Business 26%"), (0.74, "var(--c1)", "Every other major 74%")],
                              size=320) + SRC,
                        "Engineers alone are 23% of the class."))
d.add(parts.visual_step("The class in numbers.",
                        g.table(["Class of 2028", ""], [["Students", "906"], ["Applications", "7,682"],
                                                        ["Universities represented", "293"],
                                                        ["Countries represented", "67"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.recap_v2("Your major is one line", "Business, engineering, economics, science, social science and the "
                     "arts all sit in this class.", "Business <span class=acc>26%</span> · all others 74%", "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
