# 805 Score Lab studio: operating procedure (Master Prompt V7.1, adopted 19 Dec 2026)

Applies to every studio production (graphics-only videos above the daily v3 standard). The daily automated v3
Reels keep their own rules (CLAUDE.md, decisions log) until the owner approves a studio format for publishing.
Nothing from the studio is posted without the owner's authorization.

## Before building
1. Concept first (V7.1 sections 7, 21): why it matters, who cares, the assumption it challenges, the discovery,
   "the viewer will send this to ___ because ___", the personalised CTA. Concept bank: concepts-v71.md.
2. Creative distance (section 5): `python3 build/studio/kit/distance.py <new-id>` lists the last five productions'
   subject, metaphor, opening, camera, materials, techniques, structure, signature and ending from
   productions.json and flags every attribute the new production repeats. A repeat needs a reason (a recurring series).
3. Three directions (section 6): clarity, visual discovery, artistic world. Choose the best complete experience.
4. Art direction before code (section 10): composition, hierarchy, forms, colour, materials, light, type, motion.

## Building
- Reuse capabilities, not scenes (sections 3, 29): build/studio/kit (gfx, motion, typo, sound, av, production).
- Graphics only: no photographs, footage, photographic backgrounds or photorealistic people (section 2).
- Every number computed and asserted in code; the per-frame display check compares what is shown with the model.
- Required tests (section 31), each rendered and inspected before the full video: A opening, B hero craftsmanship,
  C mechanism, D signature, E final payoff with complete CTA. Style frames first, then motion.

## Checks on every render (kit/production.py writes them to qc.json)
Narration word check (wer 0), text collisions per frame, numeric display check, -14 LUFS and true peak <= -1.2 dBTP,
effect onsets against their visual events, still intervals (review prompts only, never a score), contact sheet and
phone-size sheet (390 px wide: read every label at that size).

## Scoring (section 32), unchanged weights
Viral: concept 20, opening 15, retention 20, payoff 10, shareability 15, visual originality 10, sound 5, finishing 5.
Production: art direction 15, composition 15, motion 15, transitions 10, typography 10, colour/light/materials 10,
sound 10, craftsmanship 10, finishing 5. Score rendered work only; mark shareability unassessed until audience data
exists; disclose normalisation; never a fabricated perfect score.

## After
- Plateau rule (section 27): when revisions give marginal gains, fix real defects, keep the best version, turn the
  remaining limitation into a kit capability or an audience test, and move to new topics.
- Audience database (section 25): audience-db.csv, one row per authorised publication; missing metrics written
  as "unavailable", never estimated.
- Delivery package (section 34): video, alternative, code, rationale, factual and technical verification, CTA,
  both assessments, limitations, proposed experiment.

## Master Prompt V7.7 additions (adopted 19 Dec 2026, permanent)
- Counterintuitive format where it fits: expectation, challenge, a real chance to predict (on-screen guesses while the
  viewer thinks, no long waits), reveal, why, the transferable principle, the sharing invitation.
- Proportionality: when pixels represent quantities they come from the same model as the numbers (kit/production.py
  display checks compare them every frame). Exaggerated or schematic scale is labelled; "true scale" is claimed only
  when it is true.
- Intuition versus proof: illustrations (e.g. counting pairs) are labelled as such; exact results come from the exact
  calculation, and assumptions are on screen.
- Saturation: accumulating graphics keep a hierarchy (current group lit, finished groups recede).
- Stages: A concept test, B artistic prototype, C complete production, D publication candidate (every factual,
  artistic, licensing, audio and technical check done, including a human listen). Never present A or B as D.
- Tests before a full render: A opening, B hero asset, C mechanism, D signature, E transferable principle, F complete
  CTA. The runner renders an opening and signature motion test (`tests=`) before the full video.
- Benchmark: every new production is compared with the strongest previous one (currently 07B) before approval.
- Final frame independently useful: result, mechanism, principle, assumptions, complete CTA, handle.
- Audio: the final mix is transcribed against the script (catches effects masking words), plus spectrogram,
  loudness range and clipping. Measurements are not a substitute for listening.
- Colour: frames are encoded sRGB -> BT.709 limited range and tagged (kit/av.py; round-trip error <= 3 of 255).

## Master Prompt V8.1 additions (adopted 19 Dec 2026, permanent)
- Entertainment-independence test before approval: would someone with no interest in the subject enjoy the graphics
  alone, remember them, and want to show them to someone?
- Effort goes to the single most remarkable discovery; the signature sequence is designed and rendered first.
- Continuity over crossfades: keep a meaningful element (the rope, the people, the tiles) while the world changes.
- A clear climax that differs from supporting sequences (scale, light, typography, sound), not just a bigger number.
- Dense graphics must resolve into something understandable (retract, regroup, transform).
- Precise wording: "possible birthdays", "at least two", "strictly between"; assumptions stated on screen.
- Approval gates A to H: style frames, opening, mechanism, signature, hardest transition, takeaway, CTA, full encode.
- 90-point milestone: below 90, look for a meaningful improvement; at or above 90, fix defects and propose an
  authorised audience test; otherwise move to new subjects.

## Master Prompt V8.4 additions (adopted 20 Dec 2026, permanent)
- Everyday to extraordinary: start from something recognisable (pizza, doors, potatoes, a class) and reveal the hidden relationship.
- Identify the invariant (dry matter, combined total, extra circumference, the first pick's 1 %) and give it a
  distinct, continuous visual identity (gold edge, gold fulcrum, locked labels).
- Graphical conservation: anything that represents area, mass, probability or a total is driven by one model and
  checked every frame (e.g. each pizza slice keeps its area while it changes shape).
- Probability as a field of grouped outcomes, never as a counter alone; no misleading transfers; assumptions on screen.
- Worlds, not backgrounds; camera moves only when they reveal something.
- Remove dead time before the discovery; second-by-second review.
- Implementation accountability: each revision records the request, the source file, the change, rendered evidence,
  the previous and new export hashes, and remaining limitations. Explicit version names; old exports kept.

## Master Prompt V9.1 / V8.5 directive (adopted 20 Dec 2026, permanent)
- From animated infographics to animated films: a hero object or world that stays on screen; the transformation is
  the central event; continuous camera or object motion; no static final stretch.
- Every claimed conservation is drawn from one model and checked each frame (area warp r -> s r, angle -> angle / s^2;
  exact cell and unit counts; bobs at the computed means).
- Interface safety: check every delivery with av.ig_sheet; text stays inside x 60-950, y 220-1500.
- Delivery: 1080x1920, 30 fps, H.264 BT.709 tags, AAC 48 kHz, -14 to -16 LUFS, true peak at most -1 dBTP, equal stream
  lengths, final-mix transcription.
- Accountability per production: previous version and hash, request, source, change, evidence, new hash,
  verification, limitations (docs/studio/v85-report.md is the model).

## Master Prompt V9.5 / V8.6 directive (adopted 20 Dec 2026, permanent)
- Three layers: authoritative data, graphical representation, decoration. A displayed number is computed from the
  data model only; never print a value read from an eased, sprung or elastic position.
- Discrete events change state at one defined instant (e.g. a student's class); continuous processes may show real
  intermediate values (e.g. kg during evaporation).
- Every render runs kit/integrity.py on all drawn text (reversals, percent range) plus the production's own per-frame
  assertions; audit older films with build/studio/audit_numbers.py.
- Map narrative events and audit everything after the revelation; when pacing is uncertain, render complete
  alternative edits (potato v86 a/b).
- Audience-facing wording is the minimum accurate explanation; implementation parameters stay in code and reports.
- Persistent references (ghost outlines, before bars, old-mean rings) for before/after comparisons; make the invariant
  the final hero.
- Classify issues as release blockers, meaningful improvements or polish; stop redesigning once blockers are cleared.

## Master Prompt V9.9 / V8.7 directive (adopted 21 Dec 2026, permanent)
- Visual argument first: name the expectation, contradiction, governing relationship, invariant, transformation,
  result and transferable principle before building; the animation must show why.
- One meaning per colour or effect (Monty: gold = your door only, mint = the other 99). States must read to an
  unfamiliar viewer (opened rooms show an empty plinth, not just light).
- Always name the reference base of a percentage; never label a part with a percentage of a different total
  (pizza: "Extra area = 2 small-pizza slices").
- Show changes of base visibly (potato: kg on one scale, then % of each own total, both labelled).
- Label schematic and symbolic elements as such; never invent audience behaviour; ask instead.
- Silent visual-reasoning review before approval; hybrids only when they combine strengths coherently.

## Master Prompt V10.1 (adopted 21 Dec 2026, permanent)
- Finish, verify, preserve: a new master-prompt version does not by itself mean a new video version. Limited
  corrections get new filenames; earlier exports are kept.
- Release gate per production: final export and hash, source-level model validation (e.g. validate_monty.py),
  intermediate states, automated motion scan (frame differences), automated audio, licensing, phone readability,
  interface safety, limitations, recommendation; human listen and viewing before publication.
- Progress indicators come from the event state; anchor percentages with absolute quantities; name the denominator.
- Resource split about 65% new films, 20% finishing, 15% capabilities. Keep docs/studio/benchmarks.md current;
  separate internal scores from audience results.

## Master Prompt V10.5 (adopted 21 Dec 2026, permanent; the text received ends inside section 10)
- Quality floor: new films inherit the studio's strongest craft; no return to bare primitives for hero assets
  (silhouette, geometry, material, lighting, detail, identity).
- Judge concept potential and execution separately; reject disguised conventional diagrams (a bar that looks like a
  price tag is still a bar chart).
- Extreme quantities must be experienced (scale, landmarks, continuous camera). When the camera reframes, show how:
  a live scale indicator, persistent references, an on-screen note. Say which dimensions are proportional.
- Separate the mathematical model from physical feasibility, in one concise line.
- Opening comparisons: show both alternatives as objects, not one as text.
