# V8.4 implementation and quality-control report (20 Dec 2026)

Four completed productions (stage C: narrative, soundtrack, signature, takeaway and CTA complete). Not queued;
nothing posted. Stage D needs a human listen. Previous exports kept; explicit version names.

| Production | Previous (length, sha256 prefix) | New (length, sha256 prefix) | LUFS / true peak | Final-mix transcription error | Text collisions | Number/proportion mismatches |
|---|---|---|---|---|---|---|
| studio-v84-pizza | 8.2 s, 06b99f0164513c90 | 13.64 s, d5bb43ea68cb53c3 | -14.6 / -2.8 | 0.0 | 0 | 0 |
| studio-v84-monty | 9.53 s, ff7d720609daec22 | 16.04 s, 442dd45c7463eb98 | -14.1 / -1.7 | 0.021 | 0 | 0 |
| studio-v84-averages-alt | 7.9 s, d849e139cb055501 | 13.47 s, 67c0f55e75f2d2a8 | -14.3 / -2.2 | 0.0 | 0 | 0 |
| studio-v84-potato | 13.85 s, 08d254f060e0e069 | 15.32 s, 549a12ff0bb3d671 | -14.1 / -1.8 | 0.0 | 0 | 0 |
All four: H.264 1080x1920 30 fps, BT.709 tagged, AAC 48 kHz, 0 clipped samples. Before/after frames at corresponding
moments: v84-before-after.jpg. Monty's transcription difference is the recogniser writing "won" for "one".

## Implementation record
| Request | Source | Change | Evidence |
|---|---|---|---|
| Pizza: exceptional pizza assets | pizza_v84.py `topping`, `draw_slice`, `board` | illustrated margherita (sauce, domed mozzarella pools, browned blisters, oil sheen, veined basil), charred crust band, walnut 18-inch board with 18 engraved guides | style frames, sheet |
| Pizza: action in the first second | `cutter`, frame | a pizza wheel is already cutting at frame 0, then cuts the second pizza | frame 0 |
| Pizza: area-preserving cut and rearrangement | `slice_state` | each 12-inch slice keeps its area (r^2 theta / 2) while morphing from a 45-degree wedge of 6 in to a 20-degree wedge of 9 in; 16 slices fill 16 of 18 places; checked every frame | display check: 0 mismatches |
| Pizza: missing area obvious; 12.5 %; slice qualification | frame | 2 empty places lit amber; "18-inch: 12.5% more pizza than two 12-inch pizzas"; "The gap = 2 slices of a 12-inch pizza cut into 8 equal slices." | final frame |
| Pizza: principle, CTA | frame | "Area grows with the square of the diameter", 18^2 = 324 vs 288; "Send this to your pizza-ordering friend." | final frame |
| Monty: architectural environment | monty_v84.py `facade`, `door_sprite` | night stone facade, ten floors, arched doors, ledges, sconces, lit empty rooms; frame 0 is a close-up of your door pulling back to all 100 | frame 0, sheet |
| Monty: correct probability | frame | your door 1 % (amber); the other doors one group "99% together" whose total stays 99 % as the host opens 98; then it sits in one door; camera leans in on both closed doors | sheet |
| Monty: why, assumptions, not guaranteed | frame | "Switching wins exactly when your first pick was wrong: 99 times in 100 on average."; "Prize placed at random. The host knows where it is, always opens 98 empty doors and always offers the switch." | final frame |
| Averages-alt: independent production | averages_alt_v84.py | new chalkboard world, paper cut-out students standing at their scores on one score line; not the balance-beam video | sheet |
| Averages-alt: invariant as hero | frame | the score line rests on a gold fulcrum at the combined average 60 (locked); "Everyone: avg 60"; the total written out: 40+50+60+70+80 = 300, / 5 = 60 | sheet |
| Averages-alt: transfer choreography | frame | the 60 student hops from A to B and lands on the same spot (score unchanged); chalk outlines redraw; flags 70 -> 75 and 45 -> 50 ("was" until settled); "same" marks on every badge | sheet |
| Averages-alt: principle, CTA | frame | "Moving a score that sits strictly between the two class averages can lift both. The total never moves."; "Send this to someone who always trusts the averages." | final frame |
| Potato: redesign | potato_v84.py | illustrated potato (lumpy silhouette, russet skin with eyes, cream flesh, vascular ring) cut at frame 0; the cut face becomes 100 one-kilogram cubes: 99 liquid-filled glass cubes, 1 ivory dry cube with a gold edge | frame 0, sheet |
| Potato: water and deformation | frame | water cubes drain and evaporate into vapour in a wave; the rest settle | signature |
| Potato: wording and invariant | frame | "99% water to 98% water"; "50 kg of water left, not 1 kg"; "1 kg is 1% of 100 kg, and 2% of 50 kg"; counters from the cube count | final frame |
| Potato: CTA, shorter opening | frame | "Send this to someone who thinks the answer is 99 kg."; opening line 3.5 s instead of 5.4 s | timings |

## Assessment (mine; shareability unassessed; viral normalised from 85)
| Production | Viral /85 (norm.) | Production /100 |
|---|---|---|
| Pizza v84 | 74 (87.1) | 86 |
| Monty v84 | 72 (84.7) | 84 |
| Averages-alt v84 | 71 (83.5) | 83 |
| Potato v84 | 69 (81.2) | 82 |
None reaches the 92 benchmark by my assessment. Pizza is closest.

## Remaining limitations
Pizza: slices overlap at the board centre mid-flight; 14 s is at the top of the range. Monty: 16 s; the facade is
flat (no perspective). Averages-alt: long still holds measured after the hop (reading time, but thin motion).
Potato: the potato shape is simple; drying is fast (about 1.3 s). All: soundtracks need a human listen.
