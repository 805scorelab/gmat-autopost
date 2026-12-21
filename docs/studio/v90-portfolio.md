# 805 Score Lab V9.0: next-generation portfolio, first round (21 Dec 2026)

## Selection gate (relevance, first second, prediction, surprise, graphics, accuracy, sharing, distance, feasibility)
- **A. The Penny That Doubles:** universal money question; prediction is built into the question; the surprise is
  slow for 20 days, then huge. Original hero: a penny stack drawn to height scale. Chosen for the complete film.
- **C. The Double Discount:** daily shopping relevance; the changing base is the discovery (a contracting
  percentage ruler). Strong second candidate.
- **B. The Average Speed Trap:** clear and familiar; its mechanism (time weighting) needs more original artwork to
  rise above a diagram.
- Research list (not built this round): false-positive paradox, missing-dollar puzzle, geometric series.

## A. The Penny That Doubles: complete film `studio-v90-penny.mp4`
- sha256 `39748a48c9fb3d6c085a23cc5d37ac9267360ee931c491395aaff01e463e6219`, 17.34 s, -14.0 LUFS, true peak -2.1 dBTP, 0 text collisions,
  0 integrity findings, final-mix WER 0.036.
- **Benchmark it aims to beat:** Rope Around Earth (92); scale discovery with a more universal, money-based premise.
- **Scenario (stated on screen):** day 1 pays 1 cent and each daily payment doubles; the comparison is the total of
  30 payments vs $1,000,000. Day 30 alone: $5,368,709.12. All 30: $10,737,418.23 (labelled separately).
- **Hero and argument:** the running total as a penny stack whose height is to scale (US cent 1.52 mm, US Mint; the width
  is enlarged and labelled). The camera keeps the top in view, so it zooms out about 2x per day. Each day's layer is
  shaded and bracketed against "days 1 to N-1 together": every payment is one cent more than all earlier payments combined.
  Landmarks: a 1.8 m person, Everest 8,849 m (passed on day 23), the $1,000,000 line at 152 km (passed on day 27). The
  final stack is 1,632 km tall. A day-20 gauge shows the total is still only about 1% of the million.
- **Integrity:** day labels are discrete and computed from the model. The stack grows monotonically between two
  valid days (asserted every frame). All quoted figures are asserted in source.
- **Limitations:** the final-mix recogniser heard "pays double" as "pay is double" (the clean narration check passed;
  needs a human listen); the opening holds about 1.3 s on the spinning penny; the last ~2.8 s are CTA reading.
- **Tests:** v90-penny-style-frames.jpg (key frames), v90-penny-signature-test.mp4 (day 1 to day 30).

## B. The Average Speed Trap: opening test, style frames, signature test
- Model: 60 miles at 30 mph (2 h) + 60 miles at 60 mph (1 h) = 120 miles / 3 h = 40 mph (not 45), asserted.
- Signature (v90-speed-signature-test.mp4, silent): one road travelled twice under a synchronized clock (1 h = 1 s);
  the clock face and a time ribbon fill 2 h amber, then 1 h mint; the resolution reads "120 miles / 3 hours = 40 mph".
- Style frames: night and paper treatments (v90-speed-style-frames.jpg). Status: functional prototype; the artwork
  needs an original hero before production.

## C. The Double Discount: opening test, style frames, signature test
- Model (exact fractions): $100 -> $80 -> $64; total off $36 = 36%, not 40%.
- Signature (v90-discount-signature-test.mp4, silent): a price tag measured by a percentage ruler. After the first cut
  the ruler contracts to "100% = $80 now", so the second 20% cut is visibly shorter ($16). The original tag and ruler
  stay as ghosts, and a marker shows that 40% off would be $60.
- Style frames: kraft-on-green and noir (v90-discount-style-frames.jpg). Status: strong mechanism; next step is
  hero-asset craft (a real-feeling tag, scissors, falling offcuts) and narration.

## V10.5 revision: `studio-v90b-penny.mp4` (supersedes v90 as the candidate; v90 kept)
- sha256 `b18a0ba501c60f790497e7d1057a57689940d237915b3bea8970d34b76b9324d` (17.22 s, -14.0 LUFS, true peak -2.2 dBTP, final-mix WER 0.0, 0 text
  collisions, 0 integrity findings).
- Changes: premium original cent and spin; the million as an object (100 bundles of $10,000); a live scale bar; a zoom
  note; the thought-experiment line. Evidence: v90b-penny-before-after.jpg, v90b-penny-interface.jpg.
- Self-assessment against V10.5 s.4: the Double Discount ruler and the Average Speed clock/ribbon are still close to
  conventional diagrams; not ready for production.
