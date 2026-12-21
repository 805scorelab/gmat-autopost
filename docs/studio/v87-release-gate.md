# V8.7 final release gate (21 Dec 2026)

Master Prompt V10.1. No redesigns; three limited corrections, each a new file with the earlier export preserved.
Nothing queued or posted.

**Hash discrepancy to resolve.** The SHA-256 values listed in the V8.7 release-gate directive (47dc65e3..., 4d978b9c...,
4dfe044b...) do not match the files produced here. The local hashes of the delivered v87 files were
33d6e8fd... (pizza), 72547128... (Monty) and dbfd6f47... (potato C). The copies you received probably passed through a
transfer step that changed their bytes. Please hash your downloaded copies (`shasum -a 256 file.mp4`) against the
values in this report before treating any file as the release master.

**What was not done.** No human listening review and no continuous viewing by a person; both are required before
publication. The motion and audio reviews here are automated (frame-difference scan, loudness, clipping,
transcription) and do not judge artistry.

## Pizza Paradox
- **Final selected export:** `studio-v87b-pizza.mp4`, sha256 `60dec3c9cf49df8ad95f0fec4f4b9e864ba554fc5fb8ba6e6b3f4f8ee0924166`, 13.33 s.
- **Previous export kept:** `studio-v87-pizza.mp4`, sha256 `33d6e8fdd34ac529cd6b51042399464332434968c63955a9b46455d052c64cab`.
- **Limited correction:** the pi/4 note was 27 px (about 9 pt on a phone), too small to read; it is now "area = pi/4 x diameter^2, so the pi/4 cancels" at 31 px. Nothing else changed.
- **Mathematical verification:** asserted in source: r = 6 and 9 in; 72 pi, 81 pi, extra 9 pi; +12.5% relative to the two small pizzas; the wedge is 1/9 (11.1%) of the large pizza and is labelled "Extra area = 2 small-pizza slices", never as a percentage; slice 4.5 pi; 18 x 4.5 pi = 81 pi; 501 intermediate shapes (radius x s, angle x 1/s^2) keep 4.5 pi; 324/288 = 1.125.
- **Source-level model validation:** every frame checks all 16 drawn slice areas against 4.5 pi (scaled) and the landed count (16 of 18).
- **Intermediate states:** checked at every frame by kit/integrity (0 findings) and the production's own assertions (0
  mismatches); 0 text-collision frames.
- **Continuous-motion review (automated):** all 400 frames decoded and compared frame to frame. Flagged changes:
  [[0.03, 6.9], [4.77, 7.0], [4.8, 11.2], [4.83, 11.5], [4.87, 13.1], [4.9, 13.1], [4.93, 11.6], [4.97, 9.4], [5.0, 7.2], [5.67, 6.2], [5.7, 6.4], [5.73, 6.5], [5.77, 6.7], [5.8, 6.7], [5.83, 6.8], [5.87, 6.8], [5.9, 6.8], [5.93, 6.5], [5.97, 6.5], [6.0, 6.4], [6.03, 6.1], [7.13, 7.3], [7.17, 9.0], [7.2, 9.2], [7.23, 7.6], [7.27, 8.0]]. Each flagged moment was inspected frame by frame and is an intended transition (camera push,
  cascade start, lift), with no dropped or frozen frames (1 identical pairs).
- **Audio (automated):** -14.1 LUFS, true peak -2.2 dBTP, AAC LC stereo 48 kHz, no clipped samples; final-mix
  transcript matches the script (WER 0.0).
- **Licensing:** Narration: Kokoro TTS, voice af_heart (Apache-2.0 model). Music: procedural score through the GeneralUser GS SoundFont (licence permits commercial use). Sound effects: procedural, generated in code. Fonts: Montserrat and Inter (SIL OFL). Graphics: all original, drawn in code; no photography, stock or AI imagery.
- **Smartphone readability and interface safety:** phone-size and interface-overlay sheets (v87b-pizza-phone.jpg,
  v87b-pizza-interface.jpg); all text inside x 60-950, y 220-1500.
- **Remaining limitations:** a slice in flight still passes over landed slices for a moment; the final composition carries four supporting lines under the headline (the result and CTA remain dominant).
- **Publication recommendation:** release candidate. Publish only on Pietro's explicit authorisation, after a human
  listen and a continuous viewing on a phone.

## 100-Door Monty Hall
- **Final selected export:** `studio-v87b-monty.mp4`, sha256 `8391efa9670ccfdb2d4ef33823b1b0272ba6569695292cb0765ebf90c83e9c24`, 16.11 s.
- **Previous export kept:** `studio-v87-monty.mp4`, sha256 `725471284d58eb142d9e67529828c21881dfaf9912a1d04dedff8c5d42447e2b`.
- **Limited correction:** a restrained, soft-edged dark plate (62% at most) behind the host rules and the "why" line; the 90th-percentile background brightness behind the text falls from 220 (lamp highlights) to a dark field, and the text is brightened. Nothing else changed.
- **Mathematical verification:** stay wins with probability 1/100 and switch 99/100 by exact enumeration over a uniformly placed prize, under the four on-screen assumptions; the displayed figures are strategy probabilities.
- **Source-level model validation:** validate_monty.py, all 483 frames: 100 doors; prize door 25 (seeded uniform draw); selection door 6; exactly 98 distinct doors opened, never the selection, never the prize; no door ever closes again; 2 remain; the counter equals the model count on every frame and reaches 98 at 7.40 s.
- **Intermediate states:** checked at every frame by kit/integrity (0 findings) and the production's own assertions (0
  mismatches); 0 text-collision frames.
- **Continuous-motion review (automated):** all 483 frames decoded and compared frame to frame. Flagged changes:
  [[5.43, 7.4], [5.67, 6.5], [7.83, 7.1], [8.23, 6.7], [8.27, 6.8], [8.3, 8.2], [8.33, 8.7], [8.37, 7.5], [8.4, 6.8], [8.43, 6.0]]. Each flagged moment was inspected frame by frame and is an intended transition (camera push,
  cascade start, lift), with no dropped or frozen frames (0 identical pairs).
- **Audio (automated):** -15.8 LUFS, true peak -4.5 dBTP, AAC LC stereo 48 kHz, no clipped samples; final-mix
  transcript matches the script (WER 0.0).
- **Licensing:** Narration: Kokoro TTS, voice af_heart (Apache-2.0 model). Music: procedural score through the GeneralUser GS SoundFont (licence permits commercial use). Sound effects: procedural, generated in code. Fonts: Montserrat and Inter (SIL OFL). Graphics: all original, drawn in code; no photography, stock or AI imagery.
- **Smartphone readability and interface safety:** phone-size and interface-overlay sheets (v87b-monty-phone.jpg,
  v87b-monty-interface.jpg); all text inside x 60-950, y 220-1500.
- **Remaining limitations:** the furthest opened rooms are too small for their empty plinth to read; loudness -15.8 LUFS (inside the -14 to -16 range, the quietest of the three).
- **Publication recommendation:** release candidate. Publish only on Pietro's explicit authorisation, after a human
  listen and a continuous viewing on a phone.

## Potato Paradox (edit C)
- **Final selected export:** `studio-v87b-potato-c.mp4`, sha256 `e1b0d249889b39959ad102353f80cfedb159c1c6151db52402c82d1a7e980e50`, 11.99 s.
- **Previous export kept:** `studio-v87-potato-c.mp4`, sha256 `dbfd6f47081fe43b8e8de6907a9a5b3b14a7ae803f873461bcc1bf8ed5838f71`.
- **Limited correction:** the closing line is now "99% -> 98% water: 1 percentage point, not 1% of the weight." Nothing else changed.
- **Mathematical verification:** asserted in source: 99 + 1 = 100 kg; 49 + 1 = 50 kg; 50 kg of water evaporated; dry 1 kg constant; 1% of 100 kg and 2% of 50 kg; the displayed kg is driven by the evaporation model (a continuous process).
- **Source-level model validation:** per frame: units drawn equal the kg shown outside evaporation; final 50 kg. When the view switches to "% of its own total" the headline stays "50 kg of potatoes" and both bars are labelled "100% = 100 kg" and "100% = 50 kg", so the stretched bar is not read as weight returning.
- **Intermediate states:** checked at every frame by kit/integrity (0 findings) and the production's own assertions (0
  mismatches); 0 text-collision frames.
- **Continuous-motion review (automated):** all 360 frames decoded and compared frame to frame. Flagged changes:
  none. Each flagged moment was inspected frame by frame and is an intended transition (camera push,
  cascade start, lift), with no dropped or frozen frames (0 identical pairs).
- **Audio (automated):** -14.2 LUFS, true peak -1.9 dBTP, AAC LC stereo 48 kHz, no clipped samples; final-mix
  transcript matches the script (WER 0.0).
- **Licensing:** Narration: Kokoro TTS, voice af_heart (Apache-2.0 model). Music: procedural score through the GeneralUser GS SoundFont (licence permits commercial use). Sound effects: procedural, generated in code. Fonts: Montserrat and Inter (SIL OFL). Graphics: all original, drawn in code; no photography, stock or AI imagery.
- **Smartphone readability and interface safety:** phone-size and interface-overlay sheets (v87b-potato-c-phone.jpg,
  v87b-potato-c-interface.jpg); all text inside x 60-950, y 220-1500.
- **Remaining limitations:** the last ~4.5 s are CTA reading over a still composition; the bar labels are at 26-28 px.
- **Publication recommendation:** release candidate. Publish only on Pietro's explicit authorisation, after a human
  listen and a continuous viewing on a phone.

## Averages Alternative status
- No V8.7 averages-alt exists; nothing has been submitted or approved since v86.
- The latest version, studio-v86-averages-alt, is free of the V8.5 overshoot. Displayed averages come only from the
  membership model (70/45 before the single transfer event, 75/50 after; combined 60 throughout). Per-frame assertions
  and the integrity audit report 0 findings, and the weights move monotonically between valid means.
- The original Averages (V8.1) remains the stronger candidate and is preserved. Recommendation: no further work on the
  alternative. Publish neither until authorised; V8.1 still needs its text moved up above the interface first.
