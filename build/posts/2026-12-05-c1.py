"""Carousel 2026-12-05-c1, Problem Solving: two orders, add the equations. Quant. Original question for 805 Score Lab.

2 coffees and 3 muffins cost $16. 3 coffees and 2 muffins cost $14. What do 1 coffee and 1 muffin cost together?
(A) $5 (B) $6 (C) $7 (D) $15 (E) $30
Answer B, verified in build/items/2026-12-05-c1.py (search over prices in cents).
Hand solution: add the two orders: 5 coffees + 5 muffins = $30, so 1 of each = 30 / 5 = $6.
Check: coffee $2, muffin $4 gives 4 + 12 = 16 and 6 + 8 = 14.
Wrong choices: E ($30) adds the orders and forgets to divide by 5 (trap); D ($15) divides by 2, the number of
orders; A ($5) and C ($7) fit neither order.
Difficulty: our estimate, easy to medium. Weekly plan: Saturday 08:00 carousel = Quant/DI.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-05-c1"
C, M = 2, 4
assert 2 * C + 3 * M == 16 and 3 * C + 2 * M == 14 and (16 + 14) // 5 == C + M == 6

CH = {"A": "$5", "B": "$6", "C": "$7", "D": "$15", "E": "$30"}


def cup(size, colour="var(--c1)"):
    # our own drawn coffee cup: body, handle, steam
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 64 64"><path d="M12 24h34v18a12 12 0 0 1-12 12h-10'
            f'a12 12 0 0 1-12-12z" fill="{colour}"/><path d="M46 28h4a7 7 0 0 1 0 14h-4" fill="none" '
            f'stroke="{colour}" stroke-width="5"/><path d="M22 8c-3 4 3 6 0 11M32 8c-3 4 3 6 0 11" fill="none" '
            f'stroke="{colour}" stroke-width="3" stroke-linecap="round"/></svg>')


def muffin(size, colour="var(--acc)"):
    # our own drawn muffin: domed top over a fluted case
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 64 64"><path d="M8 30a24 18 0 0 1 48 0z" '
            f'fill="{colour}"/><path d="M12 32h40l-6 26H18z" fill="{colour}" opacity=".55"/><path d="M24 34l2 22'
            f'M32 34v22M40 34l-2 22" stroke="var(--ink)" stroke-width="2" opacity=".35"/></svg>')


def order(nc, nm, total, size=64):
    cups = "".join(cup(size) for _ in range(nc))
    muffs = "".join(muffin(size) for _ in range(nm))
    return ('<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;margin:14px 0">'
            + cups + '<span style="width:18px"></span>' + muffs
            + (f'<span style="font:800 54px Montserrat;margin-left:22px">= ${total}</span>' if total != "" else "")
            + '</div>')


d = Deck("Problem Solving", ground="mint")
d.add(parts.cover_v2("Don't solve for each price.", "Quant · our estimate: easy to medium",
                     order(2, 3, 16, 70) + order(3, 2, 14, 70)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>2 coffees and 3 muffins cost $16.<br>3 coffees and 2 muffins cost $14.</b><br>"
    "<span style='font-size:34px;opacity:.8'>What do 1 coffee and 1 muffin cost together?</span>", CH,
    order(2, 3, 16, 52) + order(3, 2, 14, 52)) + "</div>")
d.add(parts.trap_v2("E", "$30", "$16 + $14 = $30 is the cost of 5 coffees and 5 muffins, not 1 of each.",
                    "Right way", "Add the orders, then divide by 5."))
d.add(parts.visual_step("Stack the two orders.", order(2, 3, 16, 96) + order(3, 2, 14, 96),
                        "Coffees: 2 + 3 = 5. Muffins: 3 + 2 = 5."))
d.add(parts.visual_step("5 of each cost $30.", order(5, 0, "", 88) + order(0, 5, 30, 88),
                        "The counts match, so the sum splits evenly."))
d.add(parts.visual_step("Divide by 5.", order(1, 1, 6, 110), "$30 / 5 = $6 for 1 coffee and 1 muffin."))
d.add(parts.visual_step("Check it.",
                        g.table(["Order", "Cost"], [["2 x $2 + 3 x $4", "$16"], ["3 x $2 + 2 x $4", "$14"]],
                                highlight_cols=(1,), font=42),
                        "Coffee $2, muffin $4. Both orders fit."))
d.add(parts.answer_v2("B", "$6", "Add the orders, divide by 5. No need to find each price."))
d.add(parts.recap_v2("Asked for a sum? Add", "When the question asks for x + y, try adding the equations first.",
                     "5x + 5y = 30, so x + y = <span class=acc>6</span>", "bulb"))
d.add(parts.cta_v2("Save it.", "Use it on your next word problem. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
