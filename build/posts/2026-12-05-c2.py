"""Carousel 2026-12-05-c2, series Grad School: pre-MBA industries in Chicago Booth's Full-Time MBA Class of 2028.

Weekly plan (docs/daily/daily-run.md 0.5): Saturday 18:00 carousel = grad school.
Facts read on 2 Dec 2026 from the primary source, https://chicagobooth.edu/mba/full-time/admissions/class-profile
(Full-Time MBA Class of 2028; the page gives no as-of date): 640 full-time MBA students; 4,383 applications submitted;
57 countries represented; average years of work experience 6. Pre-Booth industries: Consulting 24%, Financial
Services 19%, Technology 14%, Non-Profit/Government 11%, Healthcare 6%, Private Equity/Venture Capital 4%, Consumer
Products 3%, Energy 3%, Real Estate 3%, Manufacturing 2%, Retail 2%, Sports/Media/Entertainment 1%, Other 8% (these
sum to 100%). Derived on the slides: 100 - 24 = 76% came from outside consulting; 24 + 19 = 43% from consulting or
financial services, so 57% from everything else. No rankings, no admissions advice beyond what the numbers show,
no school logo (name used descriptively only). Race and test-share figures on that page are not used.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-05-c2"
IND = [("Consulting", 24), ("Financial Services", 19), ("Technology", 14), ("Non-Profit/Government", 11),
       ("Healthcare", 6), ("PE/VC", 4), ("Consumer Products", 3), ("Energy", 3), ("Real Estate", 3),
       ("Manufacturing", 2), ("Retail", 2), ("Sports/Media/Ent.", 1), ("Other", 8)]
assert sum(v for _, v in IND) == 100 and IND[0][1] == max(v for _, v in IND)
assert 100 - 24 == 76 and 24 + 19 == 43 and 100 - 43 == 57
TOP = [("Consul&shy;ting", 24), ("Finance", 19), ("Tech", 14), ("Nonprofit, gov.", 11), ("Health&shy;care", 6)]
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:26px">Source: Chicago Booth, Full-Time MBA Class of 2028 profile</div>'

d = Deck("Grad School", ground="paper")
d.add(parts.cover_v2("Guess Booth's top pre-MBA job.", "Grad school · Chicago Booth MBA, Class of 2028",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Chicago Booth, Full-Time MBA <b>Class of 2028</b>.<br><b>Which industry did the most students come from?</b>",
    {"A": "Financial services", "B": "Consulting", "C": "Technology", "D": "Non-profit / government"},
    g.people(20, cols=10, size=56), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("Consulting. 24% of the class.",
                        g.bars([v for _, v in TOP], [m for m, _ in TOP], highlight=0, unit="%", height=300)
                        + SRC))
d.add(parts.visual_step("76% came from somewhere else.",
                        g.pie([(0.24, "var(--acc)", "Consulting 24%"), (0.76, "var(--c1)", "Every other industry 76%")],
                              size=320) + SRC,
                        "Finance is close behind at 19%."))
d.add(parts.visual_step("The class in numbers.",
                        g.table(["Class of 2028", ""], [["Full-time MBA students", "640"],
                                                        ["Applications submitted", "4,383"],
                                                        ["Countries represented", "57"],
                                                        ["Average years of work", "6"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.recap_v2("Many roads in", "Consulting and finance together are 43%. The other 57% came from tech, "
                     "nonprofits, health care and more.", "Consulting <span class=acc>24%</span> · all others 76%",
                     "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
