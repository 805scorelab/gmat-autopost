"""Carousel 2026-12-03-c2, Problem Solving: seating with one rule (counting). Quant. Original question for
805 Score Lab.

Four friends, Ana, Ben, Cy and Dee, sit in a row of 4 seats. If Ana must sit in one of the two end seats, in how
many different orders can the four sit?  (A) 6 (B) 12 (C) 18 (D) 24 (E) 48
Answer B, verified in build/items/2026-12-03-c2.py (brute force over all 24 orders).
Hand solution: place the restricted person first. Ana has 2 end seats. The other 3 fill the 3 seats left in
3 x 2 x 1 = 6 ways. 2 x 6 = 12.
Wrong choices: D (24) is every order, ignoring the rule (trap); A (6) forgets Ana has two ends; C (18) and E (48)
multiply the wrong pieces.
Difficulty: our estimate, easy to medium.
"""
import sys, pathlib
from itertools import permutations
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-03-c2"
assert sum(1 for p in permutations("ABCD") if "A" in (p[0], p[-1])) == 12 == 2 * 3 * 2 * 1

CH = {"A": "6", "B": "12", "C": "18", "D": "24", "E": "48"}


def seats(labels, hot=(), size=150):
    """A row of seats; labels per seat, hot = seat indexes drawn in the accent colour."""
    out = ""
    for i, lab in enumerate(labels):
        bg = "var(--acc)" if i in hot else "rgba(255,255,255,.08)"
        ink = "var(--acc-ink)" if i in hot else "var(--ink)"
        out += (f'<div style="width:{size}px;height:{size}px;border-radius:28px;background:{bg};color:{ink};'
                f'border:4px solid var(--acc);display:flex;align-items:center;justify-content:center;'
                f'font:800 {int(size * .36)}px Montserrat">{lab}</div>')
    return f'<div style="display:flex;gap:26px;margin:26px 0">{out}</div>'


d = Deck("Problem Solving", ground="mint")
d.add(parts.cover_v2("One rule.<br>How many seatings?", "Quant · our estimate: easy to medium",
                     seats(["?", "", "", "?"], hot=(0, 3))))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>Ana, Ben, Cy and Dee sit in a row of 4 seats. Ana must sit in an end seat.</b><br>"
    "<span style='font-size:34px;opacity:.8'>In how many different orders can the four sit?</span>", CH,
    g.sticker("Counting", "var(--c1)", "#fff", -2)) + "</div>")
d.add(parts.trap_v2("D", "24", "4 × 3 × 2 × 1 = 24 counts every order. It ignores Ana's rule.",
                    "Right way", "Seat the person with the rule first."))
d.add(parts.visual_step("Step 1: Ana first.", seats(["Ana", "", "", "Ana"], hot=(0, 3)),
                        "She has 2 choices: the left end or the right end."))
d.add(parts.visual_step("Step 2: the other three.", seats(["Ana", "3", "2", "1"], hot=(0,)),
                        "3 people for the next seat, then 2, then 1: 3 × 2 × 1 = 6."))
d.add(parts.visual_step("Step 3: multiply.", g.steps(["Ana: 2 ways", "Others: 6 ways", "2 × 6 = 12"])))
d.add(parts.visual_step("Check by listing.",
                        g.table(["Ana's seat", "Orders"], [["Left end", "6"], ["Right end", "6"], ["Total", "12"]],
                                highlight_rows=(2,), font=44)))
d.add(parts.answer_v2("B", "12", "Ana takes an end (2 ways), the other three fill the rest (6 ways): 12."))
d.add(parts.recap_v2("Restricted first", "Place whoever has a rule, then count the rest.",
                     "2 × 3! = <span class=acc>12</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next counting question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
