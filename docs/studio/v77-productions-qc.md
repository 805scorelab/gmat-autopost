# V7.7 complete productions: quality-control report (19 Dec 2026)

Code: build/studio/rope_v77.py, averages_v77.py, birthday_v77.py on build/studio/kit. Not queued; nothing posted.
Stage: **C (complete production)** for all three. Every Stage D check I can run passed; the one I cannot do is a human
listen to the soundtrack, so they are not yet publication candidates.

| | Rope around Earth | Averages paradox | Birthday paradox |
|---|---|---|---|
| Duration (target) | 16.45 s (13-16) | 16.09 s (14-16) | 17.01 s (14-17) |
| Loudness / true peak | -14.3 LUFS / -1.8 dBTP | -14.2 / -2.1 | -14.1 / -1.7 |
| Narration word check (each line) | pass | pass | pass |
| Final mix transcribed vs script (WER) | 0.024 ("Earth's" for "Earth") | 0.044 ("that is" for "that's", same words) | 0.000 |
| Clipped samples / loudness range | 0 / 2.1 LU | 0 / 2.5 LU | 0 / 1.7 LU |
| Text collisions (every frame) | 0 | 0 | 0 |
| Numbers and proportions vs model (every frame) | 0 mismatches (gap px = r_px x h / r) | 0 (fulcrum = mean of scores) | 0 (pairs, bar = exact product) |
| Video | H.264 1080x1920 30 fps yuv420p, BT.709 tagged (all three) | | |
| Audio | AAC 48 kHz stereo (all three) | | |
| Effect sync | within 90 ms (detector); most within 15 ms | within 90 ms | within 115 ms (dense plucks) |
Colour pipeline: patches encoded and decoded through the tagged pipeline return within 3 of 255 per channel.

## Mathematics, proportions, assumptions
- Rope: h = 1 m / 2 pi = 15.9 cm for any radius (asserted for Earth and the ball). The loupe and the ball scene are
  true scale and labelled; the ball (12 cm) and gap (15.9 cm) are drawn from the same model, so the gap appears larger
  than the radius. Idealisation on screen. The rope's on-screen thickness at planetary scale is not to scale (unlabelled).
- Averages: 70 and 45 before, 75 and 50 after, asserted; labels never show an intermediate average ("was 70" until
  the fulcrum settles). The general principle (a score between the two averages moved from the higher class to the
  lower) is on the final frame.
- Birthday: 253 pairs shown as intuition; on-screen note that pairs overlap; exact product 365/365 x ... x 343/365 =
  49.27 %, match 50.73 % (shown 49.3 % / 50.7 %), assumptions on screen. The days the people walk to are one
  illustrative no-match outcome (not labelled as such).

## Comparison with the 07B benchmark (my assessment; shareability unassessed, normalised to 100 from 85)
| | Concept | Opening | Retention | Payoff | Originality | Sound | Finishing | Viral /85 (norm.) | Production /100 |
|---|---|---|---|---|---|---|---|---|---|
| 07B percent (benchmark) | 17 | 13 | 17 | 9 | 8 | 5 | 5 | 74 (87.1) | 85 |
| Rope | 18 | 13 | 16 | 9 | 9 | 4 | 4 | 73 (85.9) | 83 |
| Birthday | 17 | 12 | 16 | 9 | 9 | 4 | 4 | 71 (83.5) | 84 |
| Averages | 16 | 12 | 16 | 9 | 8 | 4 | 4 | 69 (81.2) | 81 |
Production breakdown (art, composition, motion, transitions, typography, colour/materials, sound, craft, finishing):
rope 13 13 12 8 8 9 7 9 4; birthday 13 13 13 8 8 9 7 9 4; averages 12 13 13 8 8 8 7 8 4.
All three rose from their development renders, but none exceeds 07B, and none exceeds 90.

## Remaining limitations (what stands between these and 90+)
- Rope: hand-placed coastlines are coarse and the clouds read as soft smudges; the 3 s final hold; the basketball seams
  are stylised.
- Birthday: secondary text (assumptions, "pairs overlap" note) is 28 to 30 px, small on a phone; illustrative days
  not labelled; the walk phase is fast for the viewer to follow every factor.
- Averages: wood grain and brass detail barely read at phone size; the headline stays fixed for 12 s; one camera move.
- All: sound is procedural and functional rather than distinctive; I cannot listen, so the soundtracks need a human ear
  before Stage D.

## Proposed audience experiment (needs authorisation)
Post the rope and 07B in the daily 18:00 experiment slot on two comparable days and compare 3-second retention,
average percentage viewed, sends per reach and non-follower reach at equal age (V7.7 section 35). Record in
docs/studio/audience-db.csv.
