# Studio sample 07 A and B (V6.8), compared with sample 06 (19 Dec 2026). Final pass on this video.

Code: build/studio/percent_v7.py (`python3 studio/percent_v7.py full A|B`). Not queued (the publisher posts only v3).
The mechanism of sample 06 is unchanged (one data model drives chips, ruler, ticks, labels and equation).

## Corrections (owner's list)
1. CTA: the complete sentence "Send this to someone who thinks +50% cancels -50%." is one typographic block, both
   lines on screen together from the first CTA word to the last frame (captions are suppressed under it).
2. Ending: the narration tail is 0.4 s (A) / 0.35 s (B); the final frame keeps developing while the CTA is spoken:
   "+50%" in the CTA and "x 1.5" in the equation light together, "cancels" lights "= 75", "-50%" lights "x 0.5".
3. Final frame simplified: the two rulers sink away; the pile re-centres at full scale; what remains is the equation,
   "Net change: -25%", the pile with "$100 target", "$75" and the red "-$25" gap, the handle and the CTA.
4. $100 target explicit: "$100 target" label and a dashed target line across both rulers in the comparison; "$100" and
   "target" on the level in the final frame.
5/6. Scale and finishing: frosted-acrylic ruler sprite (left light, highlight strip, dark far edge, lit bevel,
   engraved ticks), larger comparison rulers (104 px), bigger labels.
7. Signature: the room turns dark green, the ruler glows, widens as it compresses (squash and stretch), and its old
   "= $100" tag breaks off and tips away; a dashed connector then links the pile's "$50" to the ruler's "= $50".
8/9. Typography sits on objects and levels; three composition changes (asymmetric pile + ruler, pile + two rulers,
   centred final frame).
10. Sound: effect onsets measured against their visual events within 0 to 50 ms (blade, squeeze ratchet, chip
   landings, re-base, +100% lock, CTA).
A regression found during review and fixed: the two-base comparison sank away about 0.4 s after "+33 1/3%" appeared;
it now stays fully readable for at least 1.2 s.

## Automated visual-activity analysis (diagnostic)
Frame-to-frame mean absolute difference flags: A 1.7 to 2.9 s, 8.7 to 9.7 s, 11.8 to 15.7 s; B 7.2 to 8.3 s,
10.4 to 14.2 s. Reviewed by eye: the first two are reading time for a new base; the last is the final frame while the
CTA is spoken, with small but meaningful highlights the global measure does not register.

## Comparison
| | 06 | 07 A | 07 B |
|---|---|---|---|
| Runtime | 16.2 s | 15.8 s | 14.3 s |
| CTA on screen complete | no (split caption) | yes | yes |
| Final frame | equation + rulers + pile (crowded) | equation, net, pile with levels | same as A |
| $100 target | outline only | labelled | labelled |
| Signature | ruler compresses, room dims | + squash/stretch, falling tag, dark-green room, base connector | same as A |
| Two-base comparison on screen | 4.2 s | 4.2 s | 3.4 s |
| Checks | pass | pass, 0 collisions, 0 numeric mismatches | pass, 0 collisions, 0 numeric mismatches |
Recommendation: B as the primary candidate (every element of A in 1.5 s less; reasoning time kept), A as its
length-test partner when posting is authorized.

## Scores (my review; shareability unassessed; no audience data)
06: viral 72 of 85 assessed, production 81. 07 A: viral 73 of 85 (85.9 normalized), production 85.
07 B: viral 74 of 85 (87.1 normalized), production 85.
Per V6.8 section 30, revisions of this video stop here; the next learning comes from audience data or new topics.

## Final checks on 07B (19 Dec, after the owner chose it)
- Audio: -14.3 LUFS, true peak -1.6 dBTP, longest silence 0.45 s, narration word check wer 0 on every line.
- Readability at phone size (390 px wide sheet): every number and the CTA read clearly; the handle and the small
  "target" labels are the smallest text, by design.
- Maths: asserted in percent_v7.py; per-frame display check found 0 mismatches.
- Licensing: Montserrat and Inter (SIL OFL, licences in build/fonts), Kokoro voice model (Apache 2.0), GeneralUser GS
  SoundFont (licence allows commercial music), procedural effects (no samples). No photographs or footage.
- Technical: H.264 1080x1920 30 fps yuv420p, AAC 48 kHz stereo 192 kb/s, 14.27 s, 2.2 MB, faststart.
Result: no material defect; 07B stays as rendered.
