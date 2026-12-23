"""Carousel 2026-12-24-c1, Problem Solving: the largest amount you cannot make from packs of 3 and 5. Quant.
Original question for 805 Score Lab. Weekly plan: Thursday 08:00 carousel = Quant/DI.

Pens are sold only in packs of 3 and packs of 5. What is the largest number of pens you cannot buy exactly?
A 4, B 7, C 8, D 11, E 15. Answer B, verified in build/items/2026-12-24-c1.py (every combination up to 150).
Hand solution: buyable 3, 5, 6, 8, 9, 10. Once 8, 9 and 10 work, adding a 3-pack reaches every later number.
Not buyable: 1, 2, 4, 7. Largest 7. Shortcut for two coprime pack sizes a, b: ab - a - b = 15 - 8 = 7.
Wrong choices: A is the trap (the first gap, not the last); C = 3 + 5; D = 6 + 5; E = 5 x 3. All buyable.
Difficulty: our estimate, medium. Built by the Studio task 23 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-24-c1"
OK = {a * 3 + b * 5 for a in range(40) for b in range(30)}
assert [n for n in range(1, 60) if n not in OK] == [1, 2, 4, 7] and 3 * 5 - 3 - 5 == 7
assert all(v in OK for v in (8, 11, 15))

CH = {"A": "4", "B": "7", "C": "8", "D": "11", "E": "15"}
ACC, C1, C2 = "var(--acc)", "var(--c1)", "var(--c2)"
BAD = "#c0392b"

d = Deck("Problem of the Day", ground="mint")
d.add(parts.cover_v2("The number you can't buy", "Quant · our estimate: medium",
                     g.big_number("3s and 5s", "pens come only in these packs", ACC, 170)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>Pens come only in packs of 3 or packs of 5.</b><br>"
    "What is the largest number of pens you <b>cannot</b> buy exactly?", CH,
    g.sticker("Problem Solving", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("A", "4", "4 is the first number you can't buy. The question asks for the last.",
                    "Right way", "Find where the gaps stop."))
d.add(parts.visual_step("List what you can buy.",
                        g.table(["Pens", "Packs"], [["3", "3"], ["5", "5"], ["6", "3 + 3"], ["8", "3 + 5"],
                                                    ["9", "3 + 3 + 3"], ["10", "5 + 5"]], font=40),
                        "8, 9, 10: three in a row."))
d.add(parts.visual_step("Three in a row means no more gaps.",
                        g.steps(["8, 9, 10 work", "Add a 3-pack: 11, 12, 13", "Again: 14, 15, 16, and on forever"]),
                        "Every number from 8 up works."))
d.add(parts.visual_step("The gaps: 1, 2, 4, 7.",
                        g.number_line(0, 11, marks=[(0, "0"), (5, "5"), (10, "10")],
                                      points=[(1, BAD, "1"), (2, BAD, "2", True), (4, BAD, "4"), (7, BAD, "7", True)],
                                      ticks=1),
                        "The last gap is 7."))
d.add(parts.answer_v2("B", "7", "Check: 3 × 5 − 3 − 5 = 7."))
d.add(parts.recap_v2("Two pack sizes", "Look for a run as long as the smaller pack. After it, nothing is missing.",
                     "3 and 5: run 8, 9, 10 → <span class=acc>last gap 7</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next number properties set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
