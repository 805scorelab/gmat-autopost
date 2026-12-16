"""Carousel 2026-12-17-c1, Data Sufficiency drill: find the two-digit number. Data Insights. Original question for
805 Score Lab. Weekly plan: Thursday 08:00 carousel = Quant/DI.

n is a two-digit positive integer. What is the value of n?
(1) The digits of n add up to 11.  (2) The tens digit of n is 3 more than the units digit.
Answer C, verified in build/items/2026-12-17-c1.py (all n from 10 to 99).
Hand solution: (1) 29, 38, 47, 56, 65, 74, 83, 92: not sufficient. (2) 30, 41, 52, 63, 74, 85, 96: not sufficient.
Together t + u = 11 and t - u = 3 give t = 7, u = 4: n = 74 only. Sufficient.
Wrong choices: A and B and D need one statement to give one number, each gives 7 or 8; E is the trap, stopping
at "many options" without checking the overlap.
Difficulty: our estimate, easy to medium. Built by the Reels task 16 Dec (the 12:41 ET carousel task left no
17 Dec carousel).
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-17-c1"
L1 = [n for n in range(10, 100) if n // 10 + n % 10 == 11]
L2 = [n for n in range(10, 100) if n // 10 == n % 10 + 3]
assert L1 == [29, 38, 47, 56, 65, 74, 83, 92] and L2 == [30, 41, 52, 63, 74, 85, 96]
assert set(L1) & set(L2) == {74}

CH = {"A": "(1) alone", "B": "(2) alone", "C": "Both together", "D": "Each alone", "E": "Not enough"}
ACC, C1 = "var(--acc)", "var(--c1)"

d = Deck("Data Sufficiency", ground="paper")
d.add(parts.cover_v2("Two clues. One number?", "Data Insights · our estimate: easy to medium",
                     g.big_number("n = ?", "a two-digit number", ACC, 200)))
d.add('<div style="margin:auto 0">' + parts.question_v2(
    "<b>n is a two-digit positive integer. What is the value of n?</b><br>"
    "(1) The digits of n add up to 11.<br>(2) The tens digit of n is 3 more than the units digit.", CH,
    g.sticker("Data Sufficiency", C1, "#fff", -2)) + "</div>")
d.add(parts.trap_v2("E", "Not enough", "Each clue leaves 7 or 8 numbers, so it feels hopeless. But check where the lists meet.",
                    "Right way", "Together, look for the overlap."))
d.add(parts.visual_step("Statement (1): digits add up to 11.",
                        g.table(["", "", "", ""], [["29", "38", "47", "56"], ["65", "74", "83", "92"]], font=46),
                        "8 numbers. Not sufficient."))
d.add(parts.visual_step("Statement (2): tens is 3 more.",
                        g.table(["", "", "", ""], [["30", "41", "52", "63"], ["74", "85", "96", ""]], font=46),
                        "7 numbers. Not sufficient."))
d.add(parts.visual_step("Together: what is on both lists?",
                        g.steps(["t + u = 11", "t − u = 3", "t = 7, u = 4 → 74"]),
                        "Only 74. Sufficient."))
d.add(parts.answer_v2("C", "Both together", "Each alone gives a list. Together they meet at 74."))
d.add(parts.recap_v2("Two lists? Check the overlap", "When each statement leaves options, test them together before picking E.",
                     "Sum 11 and gap 3 → <span class=acc>74</span>", "target"))
d.add(parts.cta_v2("Save it.", "Use it on your next DS set. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
