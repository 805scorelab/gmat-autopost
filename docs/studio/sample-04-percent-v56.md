# Studio sample 04 (V5.6 graphics-only), compared with sample 03 (18 Dec 2026)

Code: build/studio/percent_v4.py. Not queued (the publisher posts only v3 Reels). All graphics are generated in code;
no photographs, stock or footage were used in any sample.

## New engine capabilities (reusable, in percent_v4.py)
- `lit_chip()`: per-pixel shaded matte-clay chip: cylindrical diffuse light on the edge, a specular streak, contact
  occlusion where chips touch, a beveled face rim, an engraved groove and an embossed 805 mark.
- `masked()` / `headline()`: masked text reveals and exits (text rises out of a slot), replacing fades.
- `fly()`: curved flight paths that let words travel and become objects.
- `trace_rect()`: a dashed outline that draws itself along its perimeter; `pour()`: a hatched fill that pours in.
- `sweep()`: a light band masked by the pile's own shape; `spotlight()`: a cached key light for the climax.
- Overlap and settle in the motion (cut anticipation, landing settle, staggered chip lift, back-out on the chain).

## Sample 03 -> sample 04
| | Sample 03 | Sample 04 |
|---|---|---|
| Duration | 21.4 s | 19.3 s |
| Opening | headline and pile; first event 0.71 s | the "-50%" leaves the headline at 0.42 s, becomes the red blade, the pile is cut at 0.79 s |
| Participation | YES / NO buttons and a 1.2 s near-silent pause | no buttons, no pause: while the question is spoken the $100 outline draws itself (1.5 s, with a pencil sound), then the red gap pours in |
| Graphics | flat chips | lit, beveled, matte-clay chips with occlusion and a cast shadow |
| Typography | headlines fade in and out | masked reveals; "+50%" flies to the pile and becomes the bracket; "+$50" grows into "+100%"; the arrow labels rise and assemble "x0.5 x1.5 = x0.75" |
| Climax | copy lands, "+100%" appears | close-up, pull back, the outline draws, the copy rises chip by chip, a light sweep runs down the pile, a key light brightens, "+$50" becomes "+100%" |
| Sound | ticks in silence | blade tick on the cut (0.79 s), clicks on each landing chip, pencil dashes on the outline, lock on "No", chip clicks on the chain (onsets measured within 0 to 20 ms of their visual events) |
Selected: sample 04 (shorter, no dead time, stronger graphics). The opening proposition, question-first order, chip
metaphor, climax and saveable final frame from sample 03 were kept.

## Checks on the encoded file
-14.3 LUFS, true peak -1.6 dBTP, longest narration gap 0.55 s, words shown = words heard, 0 text collisions on all 580
frames, contact sheet every 0.5 s viewed at phone size. Facts asserted in code. Defects found and fixed: an orphan
"then" left in the headline (2.5 to 3.5 s), busy chip edges, a cramped equation, a flying "x0.5" brushing the "$100"
label (16.53 s, caught by the checker), a 5-minute render caused by a full-size blur per frame (now 1.4 minutes).

## Scores (my review; no audience or outside-viewer data)
Viral: concept 15/20, opening 12/15, retention 16/20, payoff 9/10, shareability unassessed, originality 8/10,
sound 3/5, technical 5/5 = 68 of 85 assessed (sample 03: 67).
Production: art direction 12/15, composition 12/15, motion 12/15, transitions 8/10, typography 9/10, colour, lighting
and materials 8/10, sound 6/10, craftsmanship 8/10, finishing 5/5 = 80/100 (sample 03: 76).

## Remaining weaknesses (timestamped)
- 2.4 to 3.6 s: no headline while the copy happens; the pile carries the frame, but the top third is empty.
- Chain piles at 56% scale: the edge inserts read as fine dots; a simplified small-size chip would be cleaner.
- Narration is the synthetic af_heart voice (largest remaining gap). Gate 5 (alternative opening renders) and gate 12
  (independent review) were not done. True 3D (Blender) is not available on this machine.
