"""Carousel 2027-01-02-c1, series Grad School: the GMAT scores of Harvard's MBA Class of 2028. University carousel.

Weekly plan (build/products.py): Saturday = university, ending with the three books. First of the 3 a week (owner, 31 Dec).
Facts read on 31 Dec 2026 on the school's own page, https://www.hbs.edu/mba/admissions/class-profile (the fetch tool
served its copy retrieved 31 Dec 2026 07:45 UTC), Class of 2028: 906 students; 7,682 applications received in the
2025-2026 academic year; GMAT total median 685, middle 80% 645 to 735; GMAT 10th Edition total median 730, middle 80%
690 to 770; tests submitted: GRE 48%, GMAT 39%, GMAT 10th Edition 19%, some students sent more than one; no minimum
GMAT or GRE to apply; 67 countries; 33% international; 5.0 years of work on average.
Guess-first question: median GMAT total? Answer B (685). Wrong choices are guesses on the same 205 to 805 scale.
No rate is computed from 7,682 and 906: students in a class are not the number of offers.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import products
import graphics as g

ID = "2027-01-02-c1"
CHOICES = {"A": "655", "B": "685", "C": "735", "D": "775"}
assert all(205 <= int(v) <= 805 and v[-1] == "5" for v in CHOICES.values()) and 645 < 685 < 735
assert 48 + 39 + 19 == 106            # over 100 because some students sent more than one test
SRC = '<div style="font:600 30px Inter;opacity:.75;margin-top:30px">Source: Harvard Business School, MBA Class of 2028 profile</div>'

d = Deck("Grad School", ground="mint")
# cover picture: the GMAT scale from 205 to 805 as a dial, with the answer left open
DIAL = ('<svg viewBox="0 0 904 560" width="100%"><path d="M62 470 A390 390 0 0 1 842 470" fill="none" '
        'stroke="var(--line)" stroke-width="100"/><path d="M62 470 A390 390 0 0 1 452 80" fill="none" '
        'stroke="var(--acc)" stroke-width="100"/><text x="452" y="470" text-anchor="middle" fill="var(--ink)" '
        'style="font:800 330px Montserrat">?</text><g fill="var(--ink)" style="font:800 46px Montserrat" '
        'text-anchor="middle"><text x="62" y="545">205</text><text x="842" y="545">805</text></g></svg>')
d.add(parts.cover_v3("What GMAT got into <span class=acc>Harvard?</span>", DIAL))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "Harvard Business School, MBA <b>Class of 2028</b>.<br><b>What was the median GMAT score?</b>",
    CHOICES, g.number_line(155, 855, marks=[(205, "205"), (505, "505"), (805, "805")], ticks=50),
    ask="Comment your guess") + "</div>")
d.add(parts.answer_v2("B", "685", "Half of the reported scores were at or above 685, on the 205 to 805 scale.")
      .replace('<div class="bubble">E</div>', ""))
d.add(parts.visual_step("The middle 80%.",
                        g.number_line(605, 805, marks=[(645, "645"), (685, "685"), (735, "735")],
                                      points=[(685, "var(--acc)", "median")], span=(645, 735, "var(--c1)"), ticks=20) + SRC,
                        "About one in ten scored below 645. There is no minimum score to apply."))
d.add(parts.visual_step("685 now, 730 before.",
                        g.table(["GMAT version", "Median"], [["Current, 205 to 805", "685"],
                                                             ["10th Edition, 200 to 800", "730"]],
                                highlight_cols=(1,), font=44) + SRC,
                        "Two scales, same class. Never compare one with the other."))
d.add(parts.visual_step("More sent the GRE.",
                        g.bars([48, 39, 19], ["GRE", "GMAT", "GMAT 10th<br>Edition"], highlight=1, unit="%", height=360) + SRC,
                        "Over 100% in total: some sent more than one test."))
d.add(parts.visual_step("The class.",
                        g.table(["Class of 2028", ""], [["Applications", "7,682"], ["Students", "906"], ["Countries", "67"],
                                                        ["International", "33%"], ["Average years of work", "5.0"]],
                                highlight_cols=(1,), font=44) + SRC))
d.add(parts.recap_v2("Harvard MBA, Class of 2028", "GMAT median 685. Middle 80% from 645 to 735. No minimum.",
                     "On the older scale: <span class=acc>730</span>", "cap"))
d.add(products.offer("three-books", "Working on your own number?"))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
