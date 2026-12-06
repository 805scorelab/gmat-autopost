"""Carousel 2026-12-09-c1, series Grad School: pre-MBA industries in the Duke Fuqua Daytime MBA Class of 2028.

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 08:00 carousel = grad school.
Facts read on 6 Dec 2026 from the primary source, https://fuqua.duke.edu/programs/daytime-mba/class-profile
("Daytime Class of 2028" highlights; no data as-of date on the page; page metadata last updated 29 Oct 2026), read twice:
Class Size 359; Women 44%; International Citizens 38% (primary citizenship outside the U.S.); Average Years Work
Experience 6.0. Industries: Financial Services 21%, Government 15%, Health 13%, Technology 10%, Consulting 10%,
Non-profit / Education 7%, Consumer Goods 4%, Manufacturing 4%, Media/Sports/Entertainment 3%, Retail 3%,
Energy / Chemical / Utilities 2%, Other 8% (sums to 100, asserted below).
Guess-first question: which industry is #2? Answer Government (15%). We do not say what "Government" includes (the
page does not break it down). Derived: Government + Health = 28%, more than Technology + Consulting = 20%.
No rankings, no admissions promises, no school logo (name used descriptively only).
Built by the 3-day buffer run 6 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-09-c1"
IND = [("Financial Services", 21), ("Government", 15), ("Health", 13), ("Technology", 10), ("Consulting", 10),
       ("Non-profit / Education", 7), ("Consumer Goods", 4), ("Manufacturing", 4), ("Media/Sports/Ent.", 3),
       ("Retail", 3), ("Energy / Chemical / Utilities", 2), ("Other", 8)]
assert sum(v for _, v in IND) == 100
assert sorted(IND, key=lambda x: -x[1])[1] == ("Government", 15)
assert 15 + 13 == 28 and 10 + 10 == 20 and 21 + 15 == 36
TOP = [("Finance", 21), ("Govern&shy;ment", 15), ("Health", 13), ("Tech", 10), ("Consul&shy;ting", 10)]
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:26px">Source: Duke Fuqua, Daytime MBA Class of 2028 profile</div>'

d = Deck("Grad School", ground="paper")
d.add(parts.cover_v2("Guess Duke's #2 pre-MBA industry.", "Grad school · Duke Fuqua MBA, Class of 2028",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("cap", 200, "var(--acc)")
                     + g.big_number("#2?", "", "var(--ink)", 200) + "</div>"))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Duke Fuqua, Daytime MBA <b>Class of 2028</b>.<br>Finance is #1 at 21%.<br><b>Which industry is #2?</b>",
    {"A": "Consulting", "B": "Technology", "C": "Government", "D": "Health"},
    g.people(20, cols=10, size=56), ask="Comment your guess") + "</div>")
d.add(parts.visual_step("Government. 15% of the class.",
                        g.bars([v for _, v in TOP], [m for m, _ in TOP], highlight=1, unit="%", height=300)
                        + SRC))
d.add(parts.visual_step("Consulting and tech: 10% each.",
                        g.bars([28, 20], ["Government + Health", "Tech + Consulting"], highlight=0, unit="%", height=260)
                        + SRC,
                        "The two you might guess first sit lower."))
d.add(parts.visual_step("The class in numbers.",
                        g.table(["Class of 2028", ""], [["Class size", "359"],
                                                        ["Women", "44%"],
                                                        ["International citizens", "38%"],
                                                        ["Average years of work", "6.0"]], highlight_cols=(1,), font=44)
                        + SRC))
d.add(parts.recap_v2("Your industry is not a box to fit", "Finance leads at 21%, then government 15% "
                     "and health 13%. Many backgrounds share one class.",
                     "Finance 21% · <span class=acc>Gov. 15%</span> · Health 13%", "cap"))
d.add(parts.cta_v2("Save it.", "For your school list. Follow for more grad school facts."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
