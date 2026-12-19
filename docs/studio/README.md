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
