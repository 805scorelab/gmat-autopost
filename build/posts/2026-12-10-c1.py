"""Carousel 2026-12-10-c1, Problem Solving: ratio change after 6 runners join. Quant. Original question for
805 Score Lab.

In a club, the ratio of runners to swimmers is 3 : 5. After 6 new runners join, and no swimmers join or leave, the
ratio of runners to swimmers becomes 3 : 4. How many swimmers are in the club?
(A) 24 (B) 30 (C) 32 (D) 40 (E) 48
Answer D, verified in build/items/2026-12-10-c1.py (brute force over runners and swimmers 1 to 1,000).
Hand solution: swimmers never change, so make them the same in both ratios: 3 : 5 = 12 : 20 and 3 : 4 = 15 : 20.
Runners went from 12 parts to 15 parts: 3 parts = 6 people, 1 part = 2, swimmers 20 parts = 40.
Check: 24 : 40 = 3 : 5 and 30 : 40 = 3 : 4.
Trap: B (30), treating the 6 new runners as one part of the 3 : 5 ratio (5 x 6). A (24) is the old runner count,
C (32) and E (48) are part slips.
Difficulty: our estimate, medium. Built by the 3-day buffer run 7 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-10-c1"
assert 24 * 5 == 40 * 3 and 30 * 4 == 40 * 3 and 30 - 24 == 6
assert (12, 20) == (3 * 4, 5 * 4) and (15, 20) == (3 * 5, 4 * 5) and 6 // 3 * 20 == 40

CH = {"A": "24", "B": "30", "C": "32", "D": "40", "E": "48"}
ACC, C1, RED = "var(--acc)", "var(--c1)", "#d64545"


def blocks(n_run, n_swim, new=0, label=True):
    """Ratio parts as tiles: runners (accent), swimmers (ink), the last `new` runner tiles in red."""
    def row(n, col, name, hi=0):
        cells = "".join(f'<div style="width:38px;height:52px;border-radius:10px;background:'
                        f'{RED if i >= n - hi else col}"></div>' for i in range(n))
        lab = f'<div style="font:700 38px Inter;margin-bottom:12px">{name}: {n} parts</div>' if label else ""
        return f'<div>{lab}<div style="display:flex;gap:6px">{cells}</div></div>'
    return ('<div style="display:flex;flex-direction:column;gap:22px">' + row(n_run, ACC, "Runners", new)
            + row(n_swim, C1, "Swimmers") + '</div>')


d = Deck("Problem Solving", ground="paper")
d.add(parts.cover_v2("6 runners join.<br>How many swimmers?", "Quant · our estimate: medium",
                     g.big_number("3:5 → 3:4", "Runners : swimmers, after 6 runners join", ACC, 150)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>In a club, the ratio of runners to swimmers is 3&nbsp;:&nbsp;5. After 6 new runners join, and no swimmers join or leave, "
    "the ratio becomes 3&nbsp;:&nbsp;4. How many swimmers are in the club?</b>", CH,
    g.sticker("Problem Solving", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("B", "30", "Treats the 6 new runners as <b>one part</b>: 5 × 6 = 30. Then 30 : 36 is not 3 : 4.",
                    "Right way", "Match the part that does not change."))
d.add(parts.visual_step("Swimmers never change.", g.steps(["Before: 3 : 5", "After: 3 : 4", "Swimmers stay the same people"]),
                        "So give the swimmers the same number of parts in both."))
d.add(parts.visual_step("Make swimmers 20 parts.",
                        g.table(["", "Runners", "Swimmers"], [["3 : 5 × 4", "12", "20"], ["3 : 4 × 5", "15", "20"]],
                                highlight_cols=(2,), font=48),
                        "Same swimmers, now easy to compare."))
d.add(parts.visual_step("3 parts = 6 runners.", blocks(15, 20, new=3),
                        "12 parts to 15 parts: the 3 red parts are the 6 new runners. 1 part = 2 people."))
d.add(parts.visual_step("Swimmers: 20 × 2 = 40.",
                        g.bars([24, 30, 40], ["Runners before", "Runners after", "Swimmers"], highlight=2, height=360),
                        "Check: 24 : 40 = 3 : 5 and 30 : 40 = 3 : 4."))
d.add(parts.answer_v2("D", "40", "Swimmers stay fixed. Scale both ratios to 20 swimmer parts; the 3 extra runner parts are the 6 new runners."))
d.add(parts.recap_v2("Fix what doesn't change", "When one group stays the same, give it the same number of parts in both ratios.",
                     "3 : 5 = 12 : <span class=acc>20</span>, 3 : 4 = 15 : <span class=acc>20</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next ratio question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
