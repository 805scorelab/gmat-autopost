# Studio sample 05 (V5.9): the percent ruler that shrinks with you (18 Dec 2026)

Code: build/studio/percent_v5.py. 21.4 s. Not queued (the publisher posts only v3 Reels).

## Plateau diagnosis and the breakthrough
Samples 02 to 04 improved the chips (participation, lighting, typography) but production stayed near 80 and no
graphic showed WHY +50% falls short. Missing: the base. New visual mechanism: an elastic percent ruler attached to the
pile. When the pile halves, the ruler compresses with it (damped spring, ticks follow one after another, the room
darkens), its tag changes from "100% = $100" to "100% = $50", and the climb is measured on the new ruler:
+50% = +$25, +100% = +$50. Final frame (conceptual loop): the same $50 distance with a red -50% arrow down and a green
+100% arrow up, "Same $50. Down -50%. Back up +100%."

## Three levels considered (V5.9 section 4)
- A, premium minimalism: only the two arrows and type ("Same $50"). Clear, but no mechanism and no participation.
- B, advanced graphical storytelling: chips + elastic ruler + arrows. **Chosen**: the mechanism explains the answer.
- C, signature studio: a lit 3D ledger world with a perspective camera. Not built: no 3D engine on this machine
  (no Blender, no GPU, installs blocked). Recorded as the next architecture step.

## Kept from sample 04 (V5.9 section 3)
Hook and frame 0, "-50%" blade, copy-half mechanism, self-drawing $100 outline, lit chips, palette, masked type.

## CTA (V5.9 sections 25 to 27)
Five candidates: "Send this to the friend who says it will bounce back." / "Send this to your friend who buys the
dip." / "Challenge your study partner: -20% then +20%?" / "Save this for test day." / "Send this to your finance
friend." Chosen: the first (names a real person the viewer knows, fits investors and GMAT students, not
manipulative). Spoken and captioned over the final frame; no follow screen. reel3.narrate() gained cta=None so a
script can end with its own CTA (production default unchanged).

## Comparison with sample 04 (V5.9 section 35)
| | 04 | 05 |
|---|---|---|
| Runtime | 19.3 s | 21.4 s (+2.1 s for the explanation) |
| Why +50% falls short | stated in narration | shown by the shrinking ruler |
| Climax | +100% copy lift, light sweep (spectacle) | ruler squeeze to $50 (insight); +100% fill kept but smaller |
| Final frame | three piles and an equation | one pile, -50% and +100% arrows over the same $50 (loops to the opening) |
| CTA | "Follow for more." | "Send this to the friend who says it will bounce back." |
Regression noted: the light-sweep moment from 04 is gone; 05 is longer. Selected: 05, because the mechanism and CTA
target the measured weakness (understanding and shares), not decoration.

## Checks on the encoded file
-14.2 LUFS, true peak -1.5 dBTP, words shown = words heard, 0 text collisions on all frames. The word check caught a
real narration error during production (the voice said "twenty five percent" for "twenty five"); the line now says
"twenty five dollars". Fixed during review: a thin unreadable ruler, a zoom that pushed the pile over the caption, a
messy hovering stack, labels clipped at the left edge, labels drawn over landing chips, the handle on the top chip.

## Scores (my review; no audience data)
Viral: concept 16/20, opening 12/15, retention 15/20, payoff 9/10, shareability unassessed, originality 9/10, sound
3/5, technical 5/5 = 69 of 85 assessed (04: 68).
Production: art direction 12, composition 12, motion 12, transitions 8, typography 9, colour/lighting/materials 8,
sound 6, craftsmanship 8, finishing 5 = 80/100 (04: 80).

## Why production is stuck near 80 (V5.9 section 38: investigate the architecture)
The engine is 2D raster compositing (Pillow + OpenCV): no vector antialiasing library (cairo not installed), no 3D,
no motion blur, and a synthetic narrator. Further gains need: allowing package installs (cairo, Blender), a human
narrator, and real audience data from posting a sample.
