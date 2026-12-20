# V8.5 artistic development: implementation report (20 Dec 2026)

Master Prompt V9.1 applied (V9.0 was referenced but not supplied). Four productions rebuilt as films. V8.4 exports and
sources are untouched (build/studio/*_v84.py; MP4s archived outside the repo). Nothing queued or posted.

## Technical delivery (all four)
1080x1920, 30 fps, H.264 tagged BT.709 (primaries, transfer, matrix), AAC 48 kHz. Video and audio streams now end
together: `av.finish` pads or trims the mix to the exact video length (this fixes the V8.4 potato mismatch,
15.27 s video vs 15.32 s audio).

| Production | Length | LUFS | True peak dBTP | Text collisions (frames) | Number mismatches | Final-mix WER |
|---|---|---|---|---|---|---|
| pizza | 13.32 s | -14.1 | -2.2 | 0 | 0 | 0.0 |
| monty | 16.03 s | -14.0 | -2.1 | 0 | 0 | 0.021 |
| potato | 15.03 s | -14.1 | -2.1 | 0 | 0 | 0.0 |
| averages-alt | 16.74 s | -14.2 | -2.2 | 0 | 0 | 0.0 |

Monty's 0.021 WER is the recogniser writing "one prize" as "won prize" (homophone); every word is present.
Narration: Kokoro af_heart (Apache 2.0); music: procedural score bed through GeneralUser GS (commercial use allowed);
fonts Montserrat and Inter (SIL OFL); all sound effects procedural. No stock, photography or AI people.

## Interface safety (material defect found in V8.4)
A realistic vertical-video interface overlay (av.ig_overlay: top bar, right action column, bottom caption block) showed
that all four V8.4 exports put the CTA, assumptions and captions under the bottom interface. Every V8.5 layout keeps
text inside x 60 to 950, y 220 to 1500 (sheets: v85-*-interface.jpg). **Rope, birthday and averages V8.1 have the same
defect and need a relayout before any publication**; not changed here because it was outside this request.

## Pizza v85 (35 %)
- Previous: studio-v84-pizza, sha256 d5bb43ea68cb53c37266cd67061d553dc646ddba29c15227141500d7a17c72e6.
- Requested: equal area is not identical shape; make the transformation the central event; illustrated pizza.
- Source: build/studio/pizza_art_v85.py (new illustrated pizza, board, cutter), pizza_v85.py, kit/warp.py (new).
- Change: every slice is remapped by the area-preserving polar warp r -> s r, angle -> angle / s^2 (s = 1.5 for the
  18-inch places), shown first as a macro with its deformation grid and the label "a graphical area transformation, not
  a way to move real slices"; the other 15 cascade into the 18-inch outline. Three style frames rendered (chosen: B,
  pepperoni). Ending: 12.5% more, the extra equals 2 slices of a 12-inch pizza cut into 8, 18^2 = 324 vs 288, round
  pizzas drawn to scale.
- Verification: every frame checks each slice's area against a 45-degree slice of the small pizza; 16 of 18 places filled.
- New sha256: 8c24cf130aecb27f32a3a6167f161c75177a9d06cc06eda4409cf65173f7ed70.
- Limitations: pepperoni stretches radially in the landed slices (an honest sign of the deformation, but a viewer may
  read it as distortion).

## Monty v85 (25 %)
- Previous: studio-v84-monty, sha256 442dd45c7463eb987488350b01509936d21bfbd218a4b0f9cf71b290c3e57a08.
- Requested: an immersive architectural world, 100 choices and one prize in the first second, a cascade of 98 openings,
  two dominant final doors, a non-static ending, stated assumptions.
- Source: build/studio/kit/space.py (new: pinhole camera, projected and textured quads), monty_v85.py.
- Change: a perspective corridor of 100 doors (50 per side); the camera glides in and keeps drifting forward to the end.
  Your door is marked YOU 1%; the other 99 are tinted as one group "99% together". The host opens the 98 unchosen empty
  doors as a wave down the corridor; each spills light onto the floor and lights a ceiling lamp. The two closed doors
  lift out into STAY and SWITCH with 100-game grids (1 vs 99 lit). Assumptions on screen: prize placed at random; the
  host knows, opens 98 unchosen empty doors, always offers the switch. "Switching wins exactly when your first pick was
  wrong" (no implication that the host creates probability).
- New sha256: 5312e5ded32ab62ea8e50fc440d523abc61051e8ef5e08b896922b97025b3fbf. Reveal test: v85-monty-reveal-test.mp4.
- Limitations: during the lift the STAY door passes through a skewed perspective for about 0.3 s; the last 3 s rely on
  camera drift, glow breathing and dot shimmer rather than new events.

## Potato v85 (25 %)
- Previous: studio-v84-potato, sha256 549a12ff0bb3d671b1dc77da6fca60c19d6d46fdbebee9fcc1ccc5491652f763.
- Requested: one stylised potato hero throughout, translucent water, constant gold dry matter, "50 kg of water
  evaporated", hypothetical framing, 1 kg = 1% of 100 kg and 2% of 50 kg, 12 to 15 s.
- Source: build/studio/potato_v85.py.
- Change: a knife opens the potato at frame 0; the cross-section is exactly 100 Voronoi cells (99 translucent water, 1
  gold). 50 water cells release vapour and vanish, outer cells first, while the potato shrinks to half its area and
  the 49 remaining water cells relax around the unchanged gold cell. A mass bar of 100 one-kilo units (length
  proportional to mass) loses 50 units. Screen text: "Water 99 kg -> 49 kg. Exactly 50 kg evaporated.", "1 kg is 1% of
  100 kg, and 2% of 50 kg", "a classic hypothetical puzzle, not data about real potatoes". No grid switch.
- Verification: bar units equal the displayed mass every checked frame; asserts on 99%, 98%, 1%, 2%, 50 kg evaporated.
- New sha256: 22c56733db1fd8c2f16fd18e02fc9215e8812a2f3ac86fb8fe74d050a3e701f2. Material test: v85-potato-material-test.mp4.
- Limitations: the "Most people guess 99 kg" chip now shows only briefly before evaporation starts.

## Averages-alt v85 (15 %)
- Previous: studio-v84-averages-alt, sha256 67c0f55e75f2d2a82f04ee06ba3f18af05d4484a52639effc9c8dd26a9cd2a2c.
- Requested: an independent approach, membership first, centres of mass on one axis, one stationary combined indicator,
  the 60 keeps its identity, all three averages visible, data-driven, "strictly between" and "nonempty".
- Source: build/studio/averages_alt_v85.py (the chalkboard v84 and averages V8.1 untouched).
- Change: a brass mobile. The rail is the score axis; class A hangs on the upper tier, class B on the lower. Strings
  from each class converge on its bob, hanging at the class mean. A fixed gold needle at 60 is the combined average of
  all five. The 60 sphere stays at 60 while it drops from A to B; the bobs swing to 75 and 50. The band of scores
  strictly between 45 and 70 sweeps in for the principle (both classes nonempty).
- Opening test: v85-averages-opening-test.jpg compares "Both averages went up. Nothing improved." with "Both class
  averages went up. Nobody improved their score."; the film uses the second (it names classes and scores, so it is
  unambiguous on a silent first read).
- New sha256: 3c81f7dc54a4b2293d5c72185af86f269e637988733a019049297b7a0c7d1f7b.
- Limitations: 16.7 s (the principle line is long); motion after the transfer is gentle sway, a traced path, a needle
  glow and the band sweep.

## Not done / for the owner
- No self-scores (owner scores only). Human listen still needed on all four.
- Publication blocked until the owner authorises, and V8.1 rope/birthday/averages need the interface relayout.
