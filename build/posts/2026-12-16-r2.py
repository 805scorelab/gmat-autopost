"""Reel 2026-12-16-r2, series Meme: chat bubbles, "Me: I'll fix all my bookmarked answers at the end" /
"GMAT: you can change 3 answers per section". Voiced af_heart (speed 0.9), score v1, v3 standard (was v2).

Weekly plan (docs/daily/daily-run.md 0.5): Wednesday 21:00 Reel = meme. Original chat-bubble format drawn by us
(bubbles, simple shape face, bookmark shapes). No meme images, no real people, no characters, no logos. Nobody is
mocked for a score.
Exam fact used (docs/exam-facts.md, GMAC source [3]): you may review any question in a section and change up to 3
answers per section. Takeaway (advice, no statistic): answer each question as if it is final; bookmark only the ones
you could really fix; spend the 3 changes on clear mistakes.
Different from the 1 Dec meme carousel (2-minute guess rule): this one is about bookmarks versus the 3 changes.
Quality-log next steps applied: hook fully on screen at frame 0 (no entry animation on the first bubbles).
Built by the 3-day buffer run 13 Dec.

Rebuilt 13 Dec 2026 in the v3 standard (owner: "Make this the standard from all the videos posted from now on"):
build/reel3.py, brand.json roles, kinetic captions, stage camera, Follow outro, -14 LUFS, automated QC.
The "Pick your answer" beat is folded into the countdown (question and choices on screen for the 10 s timer);
the answer locks right after the timer (owner retention rule, 4 Dec); the trap is acted out as a chat.
Usage: python3 posts/2026-12-16-r2.py
"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-16-r2"
BLUE = "#7aa7ff"
N_MARKS, N_EDITS = 7, 3
assert N_MARKS - N_EDITS == 4

beats = [
    Beat(say='Me, halfway through Quant: I will fix every hard one at the end. The GMAT: you can change three answers per section.',
         show='Me, halfway through Quant: I will fix *every* hard one at the end. The GMAT: you can change *3* answers per section.',
         scene=('chat', {'names': ('The GMAT', 'Me'), 'messages': [('me', "I'll fix every hard one at the end."), ('them', 'You can change 3 answers per section.')]})),
    Beat(say='Saved for later: seven. Changes allowed: three. So four of them stay exactly as they are.',
         show='Saved for later: *7.* Changes allowed: *3.* So 4 of them stay exactly as they are.',
         scene=('circles', {'left': ('Saved', '7', 185), 'right': ('Changes', '3', 130), 'gap': 90})),
    Beat(say='The fix. Answer each question as if it is final. Save for later only what you could really fix. Then use the three changes on answers you know are wrong.',
         show='The *fix.* Answer each question as if it is *final.* Save for later only what you could *really* fix. Then use the 3 changes on answers you know are *wrong.*',
         scene=('list', {'title': 'The fix', 'items': ['Answer as if final', 'Save only real fixes', 'Use the 3 changes']})),
]

if __name__ == "__main__":
    main(ID, beats, series='Meme', ground='forest', cover_title='7 saved for later. 3 changes.')
