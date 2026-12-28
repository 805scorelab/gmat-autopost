"""Carousel 2026-12-29-c1, Critical Reasoning Breakdown: Calder Woodworks (must be true / inference). Verbal.
Original argument for 805 Score Lab. Weekly plan: Tuesday 08:00 carousel = Verbal.

Stimulus: At Calder Woodworks, every apprentice takes the bench test. Every apprentice who completes the joinery
course passes the bench test. No apprentice who fails the bench test is promoted. Last year, Mara, an apprentice,
was promoted.
Question: if the statements above are true, which of the following must also be true?
Answer B (Mara passed the bench test).
Why: everyone takes the test; failing rules out promotion; Mara was promoted, so she did not fail: she passed.
(A) Mara completed the joinery course: the trap. "Course -> pass" does not run backwards; she may have passed
    without the course.
(C) every apprentice who passed was promoted: reverses "promoted -> passed".
(D) Mara did not complete the course: possible, never forced.
(E) some course graduates were not promoted: nothing says so; it could be that all were promoted.
Only B follows from the statements alone. Calder Woodworks and Mara are fictional. Difficulty: our estimate, medium.
Built by the Studio task 28 Dec.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from brand import Deck, check, check_html
import parts
import graphics as g

ID = "2026-12-29-c1"
# brute-force the logic: every world (course, passed, promoted) for Mara consistent with the rules
worlds = [(c, p, r) for c in (0, 1) for p in (0, 1) for r in (0, 1)
          if (not c or p) and (p or not r) and r]          # course -> pass; fail -> not promoted; Mara promoted
assert worlds == [(0, 1, 1), (1, 1, 1)]                     # passed in every world; the course either way

CH = {"A": "Mara completed the joinery course.",
      "B": "Mara passed the bench test.",
      "C": "Every apprentice who passed the bench test was promoted.",
      "D": "Mara did not complete the joinery course.",
      "E": "Some apprentices who completed the joinery course were not promoted."}
STIM = ('<span style="font-weight:500;font-size:36px">At Calder Woodworks, every apprentice takes the bench test. '
        'Every apprentice who completes the joinery course passes the bench test. No apprentice who fails the bench '
        'test is promoted. Last year, Mara, an apprentice, was promoted.</span>')
d = Deck("Critical Reasoning Breakdown", ground="paper")
d.add(parts.cover_v2("Promoted.<br>So what's certain?", "Verbal · our estimate: medium",
                     '<div style="display:flex;align-items:center;gap:90px">'
                     + "<div>" + g.sticker("Must be true", "var(--acc)", "var(--acc-ink)", -4) + "</div>"
                     + "<div>" + g.big_number("1 of 5", "is forced", "var(--acc)", 150) + "</div></div>"))
d.add(parts.visual_step("The rules", g.steps(["Course → passes the test", "Fails the test → not promoted",
                                              "Mara was promoted"]), STIM))
q = parts.question_v2("<b>If the statements above are true, which of the following must also be true?</b>",
                      CH, g.sticker("Inference", "var(--c1)", "#fff", -2))
q = q.replace("grid-template-columns:1fr 1fr", "grid-template-columns:1fr").replace(
    "font:700 42px Inter", "font:600 30px/1.3 Inter").replace(
    "border-width:5px", "border-width:5px;flex-shrink:0")
d.add('<div style="margin:auto 0">' + q + "</div>")
d.add(parts.trap_v2("A", "She took the course?", "Course leads to a pass, but a pass does not prove the course.",
                    "Read the arrow", "A rule runs one way only."))
d.add(parts.visual_step("Every world that fits the rules",
                        g.table(["Course?", "Passed?", "Promoted?"], [["No", "Yes", "Yes"], ["Yes", "Yes", "Yes"]],
                                highlight_cols=(1,), font=44),
                        "Both are possible for Mara. Only one column never changes: she passed."))
d.add(parts.visual_step("Clear the rest.",
                        g.table(["", "Why it fails"], [["A", "Pass does not prove the course"],
                                                       ["C", "Reverses promoted → passed"],
                                                       ["D", "Possible, never forced"],
                                                       ["E", "Nothing says so"]], font=40)))
d.add(parts.answer_v2("B", "She passed", "Everyone takes the test, failing blocks promotion, and Mara was promoted."))
d.add(parts.recap_v2("Must be true", "Keep only what every possible world agrees on. Never run a rule backwards.",
                     "If A → B, then B <span class=acc>does not prove A</span>", "target"))
d.add(parts.cta_v2("Save it.", "Try it on your next inference question. New question every day."))

if __name__ == "__main__":
    for i in range(len(d.slides)):
        assert not check_html(d.html(i)), i
    paths = d.render(pathlib.Path(__file__).resolve().parents[1] / "out" / ID, stem=ID)
    print("check:", check(paths, len(d.slides)) or "PASS")
