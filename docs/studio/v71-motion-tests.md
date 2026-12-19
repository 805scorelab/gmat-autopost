# V7.1 motion tests: opening + signature for the three selected concepts (19 Dec 2026)

Code: build/studio/rope_v71.py, birthday_v71.py, averages_v71.py (all on build/studio/kit). Maths: concepts_v71.py (PASS).
Not queued. Each test is the opening and the signature with narration, captions and sound; no final frame or CTA yet.

| Test | Length | World | Checks |
|---|---|---|---|
| Rope around the Earth | 11.1 s | deep space, lit planet, glowing ivory rope, amber splice | -14.1 LUFS, TP -2.1, 0 collisions, 0 numeric mismatches |
| 23 birthdays | 13.3 s | night green string art, plucked strings | -14.1 LUFS, TP -2.2, 0 collisions, 0 numeric mismatches |
| Both averages rise | 13.2 s | warm ivory, lacquered beams, bevelled blocks | -14.2 LUFS, TP -2.0, 0 collisions, 0 numeric mismatches |
Creative distance (kit/distance.py): none of the three repeats any attribute of the five productions before it.
Effect onsets land within 15 ms of their events except slow-attack sounds (stretch, creak) and the densest plucks,
where the detector reads the later peak (up to 115 ms); by ear these sit on their events.

## Fixed during review (style frames, then motion)
OpenCV drew large circles as visible polygons (new kit ring/disc_mask); eased progress was never exactly 0, which drew
stray marks (motion.prog); the +1 m label was cut off at frame 0; the final ball was too small; the cancellation
equation now shows 2 pi r on both sides; the radius label crossed the caption; the birthday headline and counter
overlapped during the crossfade; 8 plucks fired together at frame 0; the birthday opening was too still (slow rotation,
brighter outline, shorter line 2); the averages block covered the number line; the averages hold now shows the reason
(60 is 10 below A's average and 15 above B's). Kokoro drops "centimeters" and the plural "averages": synthesiser
spelling map in voice.py and a reworded line.

## Assessment of the rendered tests (my review; retention, shareability and CTA unassessed: no full video, no audience)
| | Concept /20 | Opening /15 | Payoff /10 | Originality /10 | Sound /5 | Finishing /5 | Assessed viral /65 | Production /100 |
|---|---|---|---|---|---|---|---|---|
| Rope | 18 | 12 | 9 | 8 | 4 | 4 | 55 (84.6 normalised) | 78 |
| Birthdays | 17 | 11 | 9 | 9 | 5 | 4 | 55 (84.6 normalised) | 85 |
| Averages | 16 | 12 | 9 | 7 | 4 | 4 | 52 (80.0 normalised) | 76 |
Production breakdown (art, composition, motion, transitions, typography, colour/materials, sound, craft, finishing):
rope 12 12 12 7 8 8 7 8 4; birthdays 13 13 13 7 8 9 9 9 4; averages 11 11 12 7 8 8 7 8 4.

## Remaining limitations (next capability work, not more revisions)
- Rope: the planet is a smooth sphere; a procedural surface (terrain or cloud bands) would carry scale better. The
  collapse has no motion blur and the specular highlight smears during it.
- Birthdays: gauge labels and the assumption note are small at phone size (30 to 36 px); a 1.5 s hold on "253 pairs"
  before the gauge.
- Averages: beams and blocks are clean but plain (no wood or lacquer texture, no contact deformation); the headline
  stays fixed for the whole test; the "60" number-line label hides under the bracket.
- All: still intervals flagged during reading holds; reviewed by eye, they are reading time, but each test can be tightened
  in the full build. No final frame or CTA yet (test E belongs to the full production).

## Proposed next step
Build the birthdays video in full first (highest production score, strongest share motive, CTA "Send this to someone
who thinks you need 183 people."), then the rope. If posting is authorised, test 07B against the birthdays video as
two complete creative packages (V7.1 section 24), recorded in audience-db.csv.
