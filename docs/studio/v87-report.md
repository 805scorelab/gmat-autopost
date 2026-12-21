# V8.7 visual proof: implementation report (21 Dec 2026)

Directive V8.7 under Master Prompt V9.9. Targeted refinements, no redesigns. V8.6 exports kept. Nothing queued or
posted. No self-scores.

## Delivered
| Film | Length | LUFS | True peak | Text collisions | Spec mismatches | Integrity findings | Final-mix WER |
|---|---|---|---|---|---|---|---|
| monty | 16.11 s | -14.1 | -2.0 | 0 | 0 | 0 | 0.02 |
| pizza | 13.32 s | -14.1 | -2.1 | 0 | 0 | 0 | 0.0 |
| potato-c | 11.99 s | -14.1 | -1.2 | 0 | 0 | 0 | 0.0 |

All: 1080x1920, 30 fps, H.264 High yuv420p tagged BT.709, AAC LC 48 kHz, equal stream lengths. Monty's 0.02 WER is
the recogniser writing "one prize" as "won prize". Interface overlays: all text inside x 60-950, y 220-1500.
Full-resolution crops of dark gradients, marble texture and moving geometry (v87-*-artefact-crops.jpg) show no
visible blocking or banding.
**Duplicate detection:** 106 studio exports hashed; the only identical files are the deliberate V8.4 backup copies in
the archive (8 pairs). All three V8.7 films are new.
**Averages-alt:** not developed (sections 24 to 28). No distinct approach clearly better than the original averages
film emerged, so the original V8.1 and the v86 alternative are preserved unchanged.

## Monty v87
- Previous: studio-v86-monty 80348c7b25b01fe5eec33b4e202aae59ab32283d2f4a4a70de2a9eccb9151d07. New: 725471284d58eb142d9e67529828c21881dfaf9912a1d04dedff8c5d42447e2b.
- Reasoning made visible, with one meaning per colour: **gold** = your door only (a thick frame and a "YOUR DOOR 1%"
  plaque, kept through every transition and carried as the STAY frame); **mint** = the other 99 doors as one group
  ("the other 99 doors: 99% together"). The survivor keeps the mint outline ("last of the 99") and becomes SWITCH.
- Opened doors are visibly empty: the leaf swings inward and the room shows a lit back wall and an empty plinth
  (monty_arch_v87.interior). A counter driven by the model reads "opened: N of 98, all empty". Bloom reduced and the
  warm grade restrained, so the opened rooms no longer read as glowing panels.
- The camera ride is shortened so your door never leaves the frame (asserted every frame). Headline: "Would you
  switch?". Line kept: "Switching wins whenever your first pick was wrong." Final doors are drawn the same size;
  only the bars (one 0-100% scale) carry the strategy probabilities, "1% / 99% chance of winning".
- Verification: 100 modelled doors; 98 opened, never yours, never the prize; counter <= 98, ends at 98; stay 1/100
  and switch 99/100 by exact enumeration; the assumptions are on screen.
- Limitation: the furthest opened rooms are too small for their plinth to read; the counter and the near rooms carry
  "empty" there.

## Pizza v87
- Previous: studio-v86-pizza 602666f0344225df56e2d56e5c7bd0d82a5260c2804f366caa5b98a1a431869b. New: 33d6e8fdd34ac529cd6b51042399464332434968c63955a9b46455d052c64cab.
- Opening: diameter arrows "12 in" under each small pizza and "18 in" through the centre of the 18-inch place;
  "sizes are diameters; round pizzas drawn to scale". The prediction chips follow.
- Legibility: gentle camera (no slice or pizza cropped), shorter flights with lower arcs (fewer slices in the air at
  once), softer flight shadows (the dark blob in v86 is gone).
- Revelation: the two empty places light only after all 16 slices have landed, labelled "Extra area = 2
  small-pizza slices" (no percentage on the wedge). The 12.5% headline then reads "12.5% more area than two 12-inch
  pizzas combined", with "81 pi vs 72 pi sq in: the extra 9 pi = 2 small slices". Principle: "18^2 = 324 vs
  12^2 + 12^2 = 288 (area = pi/4 x diameter^2; the pi/4 cancels in the comparison)".
- Verification (asserts): 72 pi, 81 pi, 9 pi; 12.5% of the two small pizzas; the wedge is 1/9 (11.1%) of the large one
  and is never labelled 12.5%; each of the 18 places = one small slice = 4.5 pi; 501 intermediate shapes keep 4.5 pi;
  324/288 = 1.125.
- Limitations: during the cascade a slice in flight still passes over landed slices; the food artwork was kept
  unchanged (no further texture work in this cycle).

## Potato hybrid C (v87)
- Previous: studio-v86-potato-b 7df921add190580b091f6dc4d8ae4d69365401abc04ef6268f49394a1c89ccec (and potato-a). New: dbfd6f47081fe43b8e8de6907a9a5b3b14a7ae803f873461bcc1bf8ed5838f71.
- One narrative: A's narration (12.0 s), with the evaporation starting on "98 percent" so it has about 2 s. Mode A: before
  and after bars on one kg scale ("scale: kg, same for both"); the gold kilo is the same length in both, and the 50
  evaporated kilos stay as a dashed ghost. Mode B, on "The one dry kilo...": each bar stretches to 100% of its own
  total ("before: 100% = 100 kg", "after: 100% = 50 kg", "scale: % of its own total"), so gold reads 1 of 100 = 1%,
  then 1 of 50 = 2%: "Same 1 kg. Its share doubles." Closing distinction: "99% -> 98% is 1 point less water, not 1%
  less."
- Hook: "Would you guess 99 kg?" (the unsupported "Most people guess 99 kg" is removed).
- Asset: an organic lobed silhouette, a layered skin with lenticels, cortex shading, a stylised vascular ring and lit
  cells. The gold cell is labelled "1 kg dry matter (symbol, not anatomy)".
- Verification: units equal the kg shown outside evaporation; final 50 kg, water 49, dry 1 throughout; 99%, 98%, 1%,
  2% asserted.
- Limitation: the last ~4.5 s are CTA reading over a still composition (the narration sets the length).

## Unsupported audience claims
Search of all build code: the only audience claim was the potato line (removed). "Most people..." also appears in
two published Critical Reasoning questions, but as answer-choice text, not as a claim about viewers.

## Not verified
A human listening review (artistic sound quality and how "averages" is pronounced) and continuous viewing by a
person. Evidence here: sampled frames, overlays, crops, full encodes, automated audio, transcription and numerical
checks.
