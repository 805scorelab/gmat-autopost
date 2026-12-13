"""Reel 2026-12-13-r2, series Meme: "POV: you read the argument 3 times and still don't know what they're asking".
Voiced af_heart (speed 0.9), score v1, v3 standard (rebuilt 13 Dec after the owner approved v3: "Make this the standard").

Weekly plan (docs/daily/daily-run.md 0.5): Sunday 21:00 Reel = meme. Original "POV:" format drawn by us (a paragraph
of grey bars, a read counter, simple shape faces, question-type tags). No meme images, no real people, no characters,
no logos. Nobody is mocked for a score.
Takeaway (advice, no statistic): on Critical Reasoning, read the question line first (weaken, assumption, must be
true), then read the argument looking for that one thing. Critical Reasoning sits in Verbal (docs/exam-facts.md).
Quality-log next steps applied: hook fully on screen at frame 0 (no entry animation); short lines.
First cut ran 20.1 s; added the "each line, a different job" beat.
Built by the 3-day buffer run 10 Dec.
Usage: python3 posts/2026-12-13-r2.py"""
import sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from reel3 import Beat, main

ID = "2026-12-13-r2"
beats = [
    Beat(say="You read the argument three times. You still do not know what they are asking.",
         show="You read the argument *three times.* You still do not know what they are asking.",
         scene=("chat", dict(names=("Study partner", "You"), messages=[
             ("me", "Read it 3 times."), ("them", "What is it asking?"), ("me", "No idea.")]))),
    Beat(say="The fix. Read the question line first. Weaken, assumption, or must be true.",
         show="The *fix.* Read the question line *first.* Weaken, assumption, or must be true.",
         scene=("list", dict(title="Read this first", items=["Weaken", "Assumption", "Must be true"]))),
    Beat(say="Each one is a different job. Weaken breaks the link. Assumption finds the missing piece. Must be true stays inside the facts.",
         show="Each one is a *different job.* Weaken *breaks* the link. Assumption *finds* the missing piece. Must be true stays *inside* the facts.",
         scene=("arrows", dict(mode="jobs", lanes=[("Weaken", "break", "right"), ("Assume", "fill", "right"),
                                                   ("Must be", "inside", "right")]))),
    Beat(say="Then read the argument once, hunting for that one thing.",
         show="Then read the argument *once,* hunting for that one thing.",
         scene=("circles", dict(left=("Reads before", "3", 170), right=("Reads now", "1", 150), gap=110))),
    Beat(say="You know the job before you read. One read, not three.",
         show="You know the job *before* you read. *One read,* not three.",
         scene=("circles", dict(left=("Reads before", "3", 120), right=("Reads now", "1", 190), gap=60))),
]

if __name__ == "__main__":
    main(ID, beats, series="Meme", ground="forest", cover_title="Read it 3 times. Still lost?")
