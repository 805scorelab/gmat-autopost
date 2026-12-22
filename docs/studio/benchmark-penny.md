# 805 Score Lab permanent benchmark: The Penny That Doubles (v102 / v103)

Owner assessment of V10.2 (22 Dec 2026): virality potential 98/100, professional quality 97/100. These are the
owner's creative scores, not audience results. No production has been published yet.

This file records how the benchmark was built so the next 805 Score Lab video reaches the same craft without twenty
iterations. Reproduce the quality, not the video: no doubling pennies, no copper sunflower, no Earth stack next time
unless the new topic truly needs them.

Code: `build/studio/penny_v102.py` (foundation), `build/studio/penny_v103.py` (finishing), shared art in
`penny_v97.py`, kit in `build/studio/kit/`.

## 1. Story mechanism
- One question in the first two seconds, said and shown ("A million dollars now, or a penny that doubles...?").
- One quantity grows on screen, and the reveal is a crossing event against a persistent reference (Day 27 crosses the
  million). The headline ("THE PENNY WINS.") fires only when the model crosses the threshold, never on a timer.
- A second reveal in a new representation of the same quantity (disc to stack to planet), then a silent hold, then
  one CTA.
- Six narration beats, 18 s. The final hold is kept long enough to read; duration is not forced shorter.

## 2. One authoritative model
- Integer cents. D(n) = 2^(n-1), C(n) = 2^n - 1. Every label, count, size and event is computed from these.
- Area encoding: one unit of area = one cent; r = sqrt(V / pi); the million is a disc of exactly 100,000,000 units, so
  r_copper = R_million x sqrt(V / 1,000,000). Both discs are drawn from the same camera scale.
- Payment states shared by drawing and HUD: A completed, B next payment waiting apart (lighter, gold rim), C joining
  (running total counts coins as they land), D completed. The HUD reads the same state function the renderer uses.
- Grouped tokens: one drawn coin = 4^m cents, chosen so a coin is at least 24 px; the last coin carries the residual
  and is sized by sqrt(value / n). The legend says "about N pennies"; balances stay exact.
- Per-frame display checks (`display()` -> qc.json `numeric_integrity`): HUD = model, settled coins = completed total,
  and in the finale disc + rolls in flight + stack = all pennies.

## 3. Camera
- One zoom about a fixed centre, log-interpolated keyframes, one shared scale for every compared object.
- Frame each day to the next state's size (the waiting payment included), with margin: 1.2 x radius at the maximum.
- Inspect the whole movement range (incoming rings and storm arms), not just the settled frame.

## 4. Material
- Coins: one studio cent sprite, 8 engraving rotations, patina by age, contact shadow. Never stretched.
- Backgrounds: no enlarged tiles. Inside a zooming field use `kit/engrave.zoom_field` (two shallow log-spiral families,
  rosette-waved, analytic anti-aliasing, fades where lines crowd) with `light_map` for a key light and vignette.
  Repeated notes are kept only where they are small and read as notes.
- Never add large offsets to float32 texture coordinates (v102 root cause of the "pixelated" field).
- Navy security-paper table, emerald references, copper subject, ivory and gold type.

## 5. Rigid transformations
- `kit/rigid.py`: objects leave in compact patches (`group_by_band`, outer band first so the shape stays whole), each
  patch gathers into a rigid unit (coins turn edge-on at constant thickness), the unit flies on a curved path while it
  rotates upright, and docks exactly where its share begins. The receiving structure grows only by docked units.
- References that are not the counted objects (the million) fold into their own structure first, separately.
- Check every intermediate frame of a transformation; a good end state does not excuse a bad middle.

## 6. Typography
- HUD band at the top (day, exact total, one status line). Grouped-coin legend at 28 px.
- Final composition: the result at 92 px; results in one column beside the object (62 / 38 px); assumptions in a
  separate column (36 / 34 px) that appears during the build and stays. Nothing essential under 34 px at the end.
- Draw finale typography after the HUD shading band (v103 bug: the band dimmed text drawn before it).
- Captions at y 1462, handle at y 1600, CTA block at y 1450 after the reveal; keep x margins of at least 60 px.

## 7. Sound
- Original synthesis only (`penny_v97` sounds: flips, clusters, rain, slam, swell, glass, ticks). One clink per docked
  unit; the slam on the threshold frame; a duck under the key narration line.
- Master: -14 to -16 LUFS integrated, true peak at most -1 dBTP, AAC stereo 48 kHz. Narration word-check with retries.

## 8. Render and QC
- 1080 x 1920, 30 fps, H.264 High, bt709, AAC LC 48 kHz stereo (`kit/production.produce`).
- qc.json must show 0 text collisions, 0 numeric mismatches, 0 integrity findings, no static intervals, and the loudness
  targets. Then inspect encoded stills before, during and after every transition, threshold and CTA (sheet.jpg plus
  full-resolution crops of the busiest frames).
- Deliver exactly one MP4. Nothing from the studio is posted without the owner's authorisation.
