"""Carousel 2026-12-06-c1, Critical Reasoning Breakdown: library borrowing rule (inference, must be true). Verbal.
Original argument for 805 Score Lab.

Stimulus: At Ridgeway Library, a member who has an overdue book cannot borrow any new book until the overdue book is
returned. Last Monday, Lena borrowed two new books from Ridgeway Library.
Question: if the statements above are true, which of the following must also be true?
Answer C (when Lena borrowed the two books, she had no overdue book from Ridgeway Library): anyone with an overdue
book cannot borrow; Lena did borrow; so at that moment she had no overdue book (contrapositive of the rule).
(A) Lena has never had an overdue book at Ridgeway Library: she may have had one earlier and returned it.
(B) Lena returned an overdue book last Monday: the trap. It fits the story but is not forced; she may never have had
    an overdue book at all.
(D) Any member with no overdue book can borrow new books: reverses the rule. The rule names one thing that blocks
    borrowing; it never says that nothing else does.
(E) Lena will return the two books on time: the stimulus says nothing about the future.
Only C follows from the two statements, so no second choice is defensible.
The library and Lena are fictional. Difficulty: our estimate, easy to medium.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-06-c1"
CH = {"A": "Lena has never had an overdue book at Ridgeway Library.",
      "B": "Lena returned an overdue book last Monday.",
      "C": "When Lena borrowed the two books, she had no overdue book from Ridgeway Library.",
      "D": "Any member with no overdue book can borrow new books.",
      "E": "Lena will return the two books on time."}
d = Deck("Critical Reasoning Breakdown", ground="forest")
d.add(parts.cover_v2("She borrowed. What must be true?", "Verbal · our estimate: easy to medium",
                     '<div style="display:flex;align-items:center;gap:40px">' + g.icon("book", 180, "var(--acc)")
                     + g.big_number("?", "", "var(--ink)", 200) + "</div>"))
d.add(parts.visual_step("The facts", g.steps(["Overdue book: no new books", "Lena borrowed 2 new books"]),
                        '<span style="font-weight:500;font-size:37px">At Ridgeway Library, a member who has an overdue '
                        "book cannot borrow any new book until the overdue book is returned. Last Monday, Lena borrowed "
                        "two new books from Ridgeway Library.</span>"))
q = parts.question_v2("<b>If the statements above are true, which of the following must also be true?</b>",
                      CH, g.sticker("Must be true", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 32px/1.3 Inter")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("B", "She returned one", "It could be true. But she may never have had an overdue book at all.",
                    "Must be true", "Keep only what the facts force."))
d.add(parts.visual_step("Flip the rule.", g.steps(["Overdue → can't borrow", "Lena did borrow",
                                                  "So: nothing overdue then"]),
                        "If she had an overdue book, she could not have borrowed. She did borrow."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Maybe an old one, returned"],
                                                       ["B", "Possible, not forced"],
                                                       ["D", "Reverses the rule"],
                                                       ["E", "Says nothing on the future"]], font=40)))
d.add(parts.answer_v2("C", "Nothing overdue", "She borrowed, so at that moment nothing was overdue."))
d.add(parts.recap_v2("Must be true: proof, not story", "Pick the choice the facts force. Possible is not enough.",
                     "If A → not B, then B → <span class=acc>not A</span>", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next inference question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
