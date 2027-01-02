"""Carousel 2027-01-03-c1, Guess First (product carousel, Sunday: a surprising puzzle, answer verified in code).
Original puzzle for 805 Score Lab, verified in build/items/2027-01-03-c1.py.

Question: a 60 kg crate of fresh cucumbers is 98% water by weight. After a week of drying in the sun they are 96%
water; nothing else is lost. What do the cucumbers weigh now?
Answer D (30 kg). The dry part is fixed at 2% of 60 = 1.2 kg. After drying it is 4% of the crate: 1.2 / 0.04 = 30.
Trap B (58.8 kg, subtracting 2% of the weight). A 57.6, C 45 and E 20 match no correct step.
Difficulty: our estimate, hard. Built by the Studio task 2 Jan. Product carousel (owner, 31 Dec): ends with Guess First.
The puzzle is our own, written for this post; it is not taken from the book.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fractions import Fraction as F
from brand import Deck, check, check_html
import parts
import graphics as g
import products

ID = "2027-01-03-c1"
DRY = F(2, 100) * 60
assert DRY == F(12, 10) and DRY / F(4, 100) == 30 and 60 - DRY == F(588, 10) and 30 - DRY == F(288, 10)

CH = {"A": "57.6 kg", "B": "58.8 kg", "C": "45 kg", "D": "30 kg", "E": "20 kg"}
d = Deck("Guess First", ground="forest")
d.add(parts.cover_v2("98% water. Then 96%.<br>New weight?", "Guess first · our estimate: hard",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.sticker("Guess", "var(--acc)", "var(--acc-ink)", -4) + "</div>"
                     + "<div>" + g.big_number("60 kg", "of cucumbers", "var(--acc)", 150) + "</div></div>"))
q = parts.question_v2("A <b>60 kg</b> crate of fresh cucumbers is <b>98% water</b>. After a week in the sun they are "
                      "<b>96% water</b>. Nothing else is lost. <b>What do they weigh now?</b>", CH,
                      g.pie([(0.98, "var(--c1)", "water 98%"), (0.02, "var(--acc)", "dry 2%")], size=250))
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("B", "58.8 kg", "Taking 2% off the weight. The 2 points are a share, not 2% of the crate.",
                    "Follow the dry part", "It is the one amount the sun cannot change."))
d.add(parts.visual_step("The dry part stays 1.2 kg",
                        g.pie([(0.98, "var(--c1)", "water: 58.8 kg"), (0.02, "var(--acc)", "dry: 1.2 kg")], size=330),
                        "2% of 60 kg is 1.2 kg. Only water leaves."))
d.add(parts.visual_step("Now 1.2 kg is 4% of the crate",
                        g.pie([(0.96, "var(--c1)", "water: 28.8 kg"), (0.04, "var(--acc)", "dry: 1.2 kg")], size=330),
                        "4% of what is 1.2 kg? 1.2 / 0.04 = 30 kg."))
d.add(parts.answer_v2("D", "30 kg", "Half the weight is gone, yet the water share fell only 2 points."))
d.add(parts.recap_v2("Percent of a changing whole", "When the whole changes, anchor on the part that stays fixed.",
                     "1.2 kg = 2% of 60 = <span class=acc>4% of 30</span>", "target"))
d.add(products.inside("guess-first"))
d.add(products.what("guess-first"))
d.add(products.offer("guess-first"))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
