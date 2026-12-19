"""Reel 2026-12-20-r2, series Meme: chat bubbles, "Me: I memorized every circle formula for the GMAT" /
"GMAT Quant: arithmetic and algebra". Voiced af_heart (speed 0.9), score v1, v3 standard.

Weekly plan (docs/daily/daily-run.md 0.5): Sunday 21:00 Reel = meme. Original chat-bubble format drawn by us. No meme
images, no real people, no characters, no logos. Nobody is mocked for a score.
Exam facts used (docs/exam-facts.md): Quant is 21 questions in 45 minutes, Problem Solving only, covering arithmetic
and elementary algebra (GMAC source [1]); geometry is not in Quant (GMAC's content description [1], secondary
sources listed there). Takeaway (advice, no statistic): spend Quant study time on arithmetic and algebra
(number properties, percents, ratios, equations), not geometry formulas.
Different from earlier memes (DS repeats, x + 2, calculator, section order, break, CR reading, 3 changes).
Hook bubble on screen at frame 0 via the new opt-in chat "t0" (19 Dec). Closer beat added to reach 25 s.
Quality-log next steps applied: every spoken line tested with voice.say before the full render; no plural noun right
after "how many".
Built by the Reels task 19 Dec.
Usage: python3 posts/2026-12-20-r2.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-20-r2"
Q, MIN = 21, 45
assert Q == 21 and MIN == 45

beats = [
    Beat(say='Me, a week before the GMAT: I learned every circle formula. GMAT Quant: no geometry here.',
         show='Me, a week before the GMAT: I learned *every* circle formula. GMAT Quant: *no geometry* here.',
         scene=('chat', {'names': ('GMAT Quant', 'Me'), 'messages': [('me', 'I learned every circle formula.'), ('them', 'No geometry here.')], 't0': -0.5})),
    Beat(say='And the triangle rules? Still no. Not one shape in Quant.',
         show='And the *triangle* rules? Still no. Not one *shape* in Quant.',
         scene=('equation', {'lines': ['Circles: no', 'Triangles: no', 'Shapes in Quant: 0'], 'at': [0.0, 0.9, 2.2]})),
    Beat(say='Quant covers arithmetic and algebra. That is the whole section.',
         show='Quant covers *arithmetic* and *algebra.* That is the *whole* section.',
         scene=('circles', {'left': ('Questions', '21', 160), 'right': ('Minutes', '45', 185), 'gap': 100})),
    Beat(say='So spend your time here. Number properties. Then percent and ratio. Then algebra and word problems.',
         show='So spend your time *here.* Number properties. Then percent and ratio. Then *algebra* and word problems.',
         scene=('list', {'title': 'Study this', 'items': ['Number properties', 'Percent and ratio', 'Algebra and word problems']})),
    Beat(say='Me: okay. Moving my circle notes to the bottom drawer.',
         show='Me: okay. Moving my *circle notes* to the bottom drawer.',
         scene=('chat', {'names': ('GMAT Quant', 'Me'), 'messages': [('me', 'Circle notes: bottom drawer.')]})),
]

if __name__ == "__main__":
    main(ID, beats, series='Meme', ground='forest', cover_title='Learned every circle formula')
