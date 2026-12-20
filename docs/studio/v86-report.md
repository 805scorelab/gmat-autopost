# V8.6 final development: implementation report (20 Dec 2026)

Directive V8.6 under Master Prompt V9.5. The uploaded V8.6 text ends partway through section 7 (averages
craftsmanship); everything after that point was missing, so that section follows V9.5 and the parts received.
V8.4 and V8.5 exports and sources are untouched. Nothing queued or posted. No self-scores.

## 1. Mandatory correction: numerical animation (section 3)

**Root cause, verified in source.** `averages_alt_v85.py`, `state()`: both class weights moved with `motion.spring`
(a damped cosine that overshoots), and the label text was `round(bob[c])`, the decorative position. Rendered labels:
Class B 45, 47, 49, 51, 52, 50 and Class A 70, 72, 74, 76, **77**, 75 (A was also wrong; the directive noted B only).

**Fix (averages_alt_v86.py).** Three layers. (A) `truth(t, T)`: the membership in force, which changes at one
discrete event (the 60 lands in class B); every displayed average is computed from it. (B) the weights travel between
the two valid means on a monotone ease and never past them; while travelling, no value is printed. (C) sway and glow,
never read by a number. Per-frame assertions: labels equal 70/45 before the event and 75/50 after, combined 60 always,
each weight stays inside its two valid means.

**Reusable validation (kit/integrity.py, wired into production.produce).** Every string drawn is logged
(`typo.TEXT`) and audited every frame: reversals (a value that moves and comes back within 1.5 s, the signature of
spring/elastic/overshoot), percentages outside 0 to 100. Self-test: `build/studio/test_integrity.py` (catches the
V8.5 sequence, passes monotone change and discrete steps). Each render's qc.json now carries `numeric_integrity`.

**Audit of every completed production** (`build/studio/audit_numbers.py`, frames re-rendered from source at 15 fps
with the narration already made; results in docs/studio/v86-numeric-audit.json):

| Production | Findings |
|---|---|
| percent 07B (preferred candidate) | 0 |
| rope v77, v81 | 0 |
| birthday v77, v81 | 0 |
| averages v77, v81 | 0 |
| pizza, Monty, averages-alt, potato v84 | 0 |
| pizza, Monty, potato v85 | 0 |
| **averages-alt v85** | **2 (the defect above)** |
| all V8.6 renders (checked inline at 30 fps) | 0 |

Scope limit: the audit reads displayed numbers. It does not judge graphics. Springs and overshoots that still move
quantity-bearing graphics without printing a wrong number: 07B's ruler length at the squeeze and rebase, the averages
v77/v81 beam tilt, Monty v84/v85 door swings, and OUT_BACK pops on labels in rope, birthday and averages. None prints
a false value. 07B's ruler briefly overshoots the $50 length, which is worth reviewing before publication (class B below).

Also fixed in the kit: the true-peak limiter now tries down to -7 dB and fails the render if the result is above
-1 dBTP (one Monty mix measured -0.5 dBTP before this).

## 2. Deliverables and technical verification

All: 1080x1920, 30 fps, H.264 tagged BT.709, AAC 48 kHz, equal stream lengths, final mix transcribed against the script.

| Production | Length | LUFS | True peak | Text collisions | Spec mismatches | Integrity findings | Final-mix WER |
|---|---|---|---|---|---|---|---|
| pizza | 13.32 s | -14.1 | -2.1 | 0 | 0 | 0 | 0.0 |
| monty | 16.12 s | -14.1 | -2.1 | 0 | 0 | 0 | 0.0 |
| potato-a | 11.49 s | -14.2 | -2.1 | 0 | 0 | 0 | 0.0 |
| potato-b | 15.03 s | -14.3 | -2.2 | 0 | 0 | 0 | 0.0 |
| averages-alt | 14.86 s | -14.1 | -2.1 | 0 | 0 | 0 | 0.0 |

Interface overlay sheets (v86-*-interface.jpg): every text line inside x 60-950, y 220-1500.

## 3. Pizza v86 (production A)
- Previous: studio-v85-pizza, sha256 8c24cf130aecb27f32a3a6167f161c75177a9d06cc06eda4409cf65173f7ed70.
- Requested: simpler audience wording, rigorous transformation kept, Neapolitan test, polish.
- Source: build/studio/pizza_v86.py.
- Change: macro labels "radius x s / angle x 1/s^2 / area x 1" replaced by "Same area. / Different shape." with a
  readable two-line qualification in a panel ("Each slice is redrawn with its area kept. / Real slices can't be
  reshaped like this."). Neapolitan pizza tested against pepperoni inside the film (v86-pizza-neapolitan-vs-pepperoni.jpg)
  and chosen: it reads as more individual, and stretched basil looks natural where stretched pepperoni looked distorted. The extra
  area is now the ending's hero: the empty 40-degree wedge glows amber with an outline and the label "the extra 12.5%".
- Verification (asserts): 6 in / 45 deg and 9 in / 20 deg sectors both 4.5 pi in^2; 501 intermediate shapes keep
  4.5 pi; extra = 9 pi = 12.5% of 72 pi; every frame checks all 16 slice areas.
- New sha256: 602666f0344225df56e2d56e5c7bd0d82a5260c2804f366caa5b98a1a431869b.
- Limitation: the camera close-up still lets a neighbouring pizza crowd the frame edge briefly.

## 4. Monty v86 (production B)
- Previous: studio-v85-monty, sha256 5312e5ded32ab62ea8e50fc440d523abc61051e8ef5e08b896922b97025b3fbf.
- Requested: deliberately designed architecture (V8.4 craft plus V8.5 cinematography), an extraordinary cascade,
  probability wording "1% / 99% chance of winning", verified elimination model.
- Source: build/studio/monty_arch_v86.py (new), monty_v86.py.
- Architecture: each wall bay is an elevation drawing mapped in true perspective: fluted half pilasters with
  capitals and bases, ashlar coursing, plinth, cornice with dentils, moulded arched architrave with keystone, brass
  sconce; arched panelled leaves with fanlights; polished marble floor with inlay borders and reflections rendered from
  mirrored geometry; coffered ceiling with lamps; a grand arched window at the end. Three treatments rendered
  (v86-monty-style-frames.jpg: ivory, deco, travertine); ivory chosen (V8.4 lineage, clearest arch silhouettes).
- Cascade: the 98 doors swing inward in a wave down the corridor, each room lights, sconces and lamps follow, the
  whole scene grades from cool to warm, and the camera rides the wave. The corridor then dims, leaving the two closed
  doors, which rise into STAY / SWITCH with probability bars filled from the authoritative values (monotone):
  "1% chance of winning" and "99% chance of winning". Narration: "That is a ninety nine percent chance."
- Data model (asserts): prize placed by a seeded uniform draw; the host opens all doors except yours and the prize;
  98 opened; never yours, never the prize; exact enumeration gives stay 1/100 and switch 99/100. Per-frame check: 99 closed
  unchosen doors before the wave, exactly 1 after.
- New sha256: 80348c7b25b01fe5eec33b4e202aae59ab32283d2f4a4a70de2a9eccb9151d07. Cascade test: v86-monty-cascade-test.mp4.
- Limitations: the seed was chosen so the prize door sits at mid depth, where it can be seen; 16.1 s, at the top of the range.

## 5. Potato v86 (production C), two complete edits
- Previous: studio-v85-potato, sha256 22c56733db1fd8c2f16fd18e02fc9215e8812a2f3ac86fb8fe74d050a3e701f2.
- Both: a frozen "before 100 kg" bar above the live bar on one kg scale (1 kg = 7 px on both); the 50 evaporated
  units stay as a dashed ghost; a dashed outline of the original potato persists; the qualification now reads "a
  hypothetical puzzle; the drawing is schematic, not to scale".
- A (11.5 s, sha256 1104c1e58d8bea324db44a050a65910b5cdbb3bae628830b63716143dd32b39b): shorter narration; ends on "1 kg is 1% of 100 kg, and 2% of 50 kg".
- B (15.0 s, sha256 7df921add190580b091f6dc4d8ae4d69365401abc04ef6268f49394a1c89ccec): v85 narration plus a second perspective: the live bar is re-read as shares of
  its 50 kg (it stretches to the same length as the before bar), so the same gold kilo goes from 1 of 100 to 1 of 50:
  "Same 1 kg. Its share doubles."
- **Selected: B.** In A the evaporation is about one second and the answer lands without its mechanism; B gives the
  evaporation time and adds a genuine second discovery. A is kept as a complete alternative.
- Verification: units drawn equal the kg shown outside evaporation; final 50 kg; dry constant; asserts on 99%, 98%,
  1%, 2%, 50 kg evaporated. Evaporation is treated as a continuous process (intermediate kg are real values).
- Limitation: B's last 4 s are reading time for the CTA.

## 6. Averages-alt v86 (production D)
- Previous: studio-v85-averages-alt, sha256 3c81f7dc54a4b2293d5c72185af86f269e637988733a019049297b7a0c7d1f7b.
- Numerical fix: section 1. Craft: engraved brass rail with minor ticks, hooks, plumb weights for class centres of
  mass, walnut back wall. Persistent reference: rings at the old means ("was 70", "was 45") stay beside the new ones.
  The invariant is the final hero: the gold needle at 60 glows and "all five: 60" grows into the CTA. Shorter
  principle line ("It works for any score strictly between the two class means"); the on-screen text keeps
  "from the higher class to the lower (both nonempty)". 14.9 s (v85: 16.7 s).
- New sha256: 0ca45ab8a2914e7fb3ee8dc82b35dfa17391513929fcafa31a166e5917d865b4.
- Limitation: between the transfer (about 2 s) and the principle the motion is gentle; the original averages V8.1
  remains the stronger historical candidate, and this edit has not changed that comparison by itself.

## 7. Release-blocker classification (section 17)
A. Mandatory blockers: averages-alt numeric overshoot (fixed); out-of-range true peak in one Monty mix (fixed, guard
   added). Still open before any publication: a human listen on all four (artistic sound and pronunciation of
   "averages", which is synthesised as "ave-ridges"), and the relayout of rope, birthday and averages V8.1 under the
   interface (found in V8.5, unchanged).
B. Meaningful improvements: review 07B's decorative ruler overshoot; Monty camera pass on the lift; averages-alt
   middle section.
C. Optional polish: pizza close-up framing; potato B tail.

## 8. Evidence level
Sampled frames, interface overlays, phone-size sheets, standalone tests and full encodes with automated audio and
numerical checks. No continuous human audiovisual review and no audience data.
