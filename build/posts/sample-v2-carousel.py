"""Sample carousel in the v2 style (owner, 28 Nov): a graphic on every slide. Same verified question as the v2 Reel
sample (items/sample-weighted-avg.py): 20 students average 70, 30 average 80, average of all 50 = 76 (C); trap B."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "sample-v2-carousel"
CH = {"A": 74, "B": 75, "C": 76, "D": 77, "E": 78}
d = Deck("Problem of the Day", ground="paper")
d.add(parts.cover_v3("Two classes.<br>One <span class=acc>average?</span>",
                     '<div style="display:flex;gap:56px;align-items:flex-end;justify-content:center">'
                     + g.people(20, "var(--c1)", cols=5, size=66, gap=12) + g.people(30, "var(--c2)", cols=5, size=66, gap=12)
                     + "</div>"), ground="forest")
d.add(parts.question_v2("Class A: <b style='color:var(--c1)'>20 students</b>, average <b>70</b>.<br>"
                        "Class B: <b style='color:var(--c2)'>30 students</b>, average <b>80</b>.<br>"
                        "<b>What is the average of all 50?</b>", CH,
                        g.bars([70, 80], ["A · 20", "B · 30"], colours=["var(--c1)", "var(--c2)"], height=150,
                               max_value=80)))
d.add(parts.trap_v2("B", 75, "Averages 70 and 80 as if both classes were the same size.",
                    "Weigh it", "Class B has more students, so it pulls harder."))
d.add(parts.visual_step("Turn averages into totals.",
                        g.bars([1400, 2400], ["20 × 70", "30 × 80"], colours=["var(--c1)", "var(--c2)"], height=330),
                        "Total points: 1400 + 2400 = <b>3800</b>"))
d.add(parts.visual_step("Divide by everyone.", g.big_number("3800 ÷ 50", "", "var(--ink)", 120)
                        + g.big_number("= 76", "average of all 50 students", "var(--acc)", 170)
                        + '<div style="margin-top:40px">' + g.people(50, "var(--c1)", cols=10, size=52, highlight=30,
                                                                     highlight_colour="var(--c2)") + "</div>"))
d.add(parts.answer_v2("C", 76, "Not 75: the bigger class pulls the average toward 80."))
d.add(parts.visual_step("Shortcut: it tips.", g.balance("20", 20, "30", 30)
                        + g.number_line(70, 80, marks=[(70, "70"), (80, "80")], points=[(75, "var(--red)", "75?"),
                                        (76, "var(--acc)", "76")], ticks=1),
                        "30 of 50 = 3/5 of the way from 70 to 80."))
d.add(parts.recap_v2("Weighted average", "Multiply each average by its size, add, divide by the total.",
                     "(20 × 70 + 30 × 80) ÷ 50 = <span class=acc>76</span>", "bulb"))
d.add(parts.cta_v2())

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
