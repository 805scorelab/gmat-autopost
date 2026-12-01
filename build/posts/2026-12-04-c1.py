"""Carousel 2026-12-04-c1, Problem Solving: compound interest over 2 years. Quant. Original question for
805 Score Lab.

$1,000 is put in an account that pays 10% interest, compounded once a year. How much interest is earned in total
after 2 years?  (A) $100 (B) $200 (C) $210 (D) $220 (E) $1,210
Answer C, verified in build/items/2026-12-04-c1.py (year-by-year loop).
Hand solution: year 1 earns 10% of 1,000 = 100, balance 1,100. Year 2 earns 10% of 1,100 = 110. 100 + 110 = 210.
Wrong choices: B (200) is simple interest, 10% of 1,000 twice (trap); A (100) is one year only; D (220) takes 10% of
1,100 twice; E (1,210) is the final balance, not the interest.
Difficulty: our estimate, easy to medium. Weekly plan: Friday 08:00 carousel = Quant/DI.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-04-c1"
bal = [1000]
for _ in range(2):
    bal.append(bal[-1] + bal[-1] // 10)
assert bal == [1000, 1100, 1210] and bal[-1] - bal[0] == 210

CH = {"A": "$100", "B": "$200", "C": "$210", "D": "$220", "E": "$1,210"}


def coins(n, size=70):
    return ('<div style="display:flex;gap:12px;flex-wrap:wrap;margin:20px 0">'
            + "".join(g.icon("coin", size, "var(--acc)") for _ in range(n)) + "</div>")


d = Deck("Problem Solving", ground="paper")
d.add(parts.cover_v2("10% a year.<br>Not $200.", "Quant · our estimate: easy to medium",
                     coins(10, 72) + g.sticker("$1,000 · 2 years · 10%", "var(--c1)", "#fff", -3)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>$1,000 earns 10% interest, compounded once a year.</b><br>"
    "<span style='font-size:34px;opacity:.8'>How much interest is earned in total after 2 years?</span>", CH,
    g.sticker("Percents", "var(--c1)", "#fff", -2)) + "</div>")
d.add(parts.trap_v2("B", "$200", "10% of $1,000, twice. That is simple interest: year 2 ignores year 1's $100.",
                    "Right way", "Each year takes 10% of the new balance."))
d.add(parts.visual_step("Year 1: 10% of $1,000.", coins(10, 72),
                        "$100 of interest. The balance is now $1,100."))
d.add(parts.visual_step("Year 2: 10% of $1,100.", coins(11, 72),
                        "$110 of interest. The extra $10 is interest on interest."))
d.add(parts.visual_step("Add the two years.",
                        g.table(["Year", "Start", "Interest", "End"],
                                [["1", "$1,000", "$100", "$1,100"], ["2", "$1,100", "$110", "$1,210"],
                                 ["Total", "", "$210", ""]], highlight_rows=(2,), font=40)))
d.add(parts.visual_step("Compound vs simple.",
                        g.bars([200, 210], ["Simple", "Compound"], highlight=1, unit="", height=300),
                        "Same rate, same years: compounding adds the $10."))
d.add(parts.answer_v2("C", "$210", "$100 in year 1 plus $110 in year 2. Not E: $1,210 is the balance."))
d.add(parts.recap_v2("New balance, new 10%", "Compound interest: take the percent of the latest balance.",
                     "100 + 110 = <span class=acc>210</span>", "coin"))
d.add(parts.cta_v2("Save it.", "Use it on your next percent question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
