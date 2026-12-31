# Decisions log (newest first; a newer explicit decision outranks every skill and doc)

## 31 Dec 2026 (owner): products and universities in the carousels
- Owner: "sponsorize products in carousels posted 4 time weekly", "carousels about universities posted 3 times weekly with
  product sponsorized at the end", "when i say product i mean products from our website".
- From 1 Jan 2027 the daily 08:00 carousel is a product carousel on Mon, Wed, Fri and Sun and a university carousel on
  Tue, Thu and Sat. Rules: docs/daily/daily-run.md section 0.4. Products, prices and week: build/products.json. Slides and
  checks: build/products.py. schedule.py and check_manifest.py enforce the plan.
- Read as 4 + 3 = the 7 existing slots, not extra posts. Meme carousels and pure GMAT carousels end; every product
  carousel still teaches one question first.

## 30 Dec 2026 (owner): Instagram library music on Reels
- **Every Reel gets a track from Instagram's own library**, chosen and attached automatically (Meta Audio API), at no cost.
  Replaces our own score on the published Reel; our score stays as the fallback. How it works, limits, off switch:
  docs/music.md. Settings: config/music.json.
- Films are now rendered twice: with our score, and `-clean` without it. gate.py and schedule.py handle the second file by
  themselves; the production task changes nothing. Keep writing "Original audio by 805 Score Lab." in captions: publish.py
  replaces that line with the music credit when a track is attached.
- **Louder (owner, 16:57 Rome):** "The music needs to be louder, it is impossible to hear". Then, 17:05, on
  the version 11 LU under the voice: "Louder". Narrated Reels: volume 35 to 85, 6 LU under the voice. Do not lower it.
- **Sound effects halved (owner, 17:11 Rome):** "annoying and too loud". Effects sit 10 dB lower in every mix (reel3.py
  build_audio: -6 to -16 dB), which sounds about half as loud. Do not raise them in a film script. The three films queued
  for 30 Dec were remixed (same picture, narration and timing).
- A music problem never stops a Reel. Original sounds of other accounts are off (licence unknown).

## 30 Dec 2026 (owner): weekly numbers email
- The owner asked for one email every Sunday, 8:00 New York time, with the week's followers, views, sales and what is
  needed from him, for this channel and Systems Over Tasks. This overrides "no reports" for that one email only.
  A scheduled task in the project "The Automation Code" sends it.
- publish.py --insights (and the daily refresh) also writes performance.json "account_week": account views and reach for the
  last 7 complete Eastern days and the 7 before. Read only; null or "error" means not available, never zero.

## 7 Dec 2026 (weekly review, owner-approved process of 4 Dec)
- **Trial Reel fallback fixed (Reels task, 18:20 ET):** Meta refused the first trial Reel (7 Dec r3, code 10, subcode 2207081: the account does not yet meet the trial Reel requirements). The fallback to a normal Reel (4 Dec decision) did not fire because Meta's message is in Italian and the check looked for the word "trial"; 3 hourly runs failed and the post hit MAX_ATTEMPTS. publish.py now also matches subcode 2207081; 7 Dec r3 attempts reset to 0 so it posts late as a normal Reel. Until the account qualifies, every 18:00 r3 goes out as a normal Reel and lands on the grid between r1 and r2.
- **Weekly review 1 (docs/plans/weekly/2026-12-07.md), from Thu 10 Dec:** (1) meme Reels 4 to 2 a week (Wed, Sun 21:00); Tue and Fri 18:00 trials and 21:00 Reels become GMAT tricks. Meme median reach 114 (n = 3) vs GMAT Quant 256.5 (n = 16). (2) GMAT trick Reels favour number properties, counting, digits, remainders, averages (median reach 1,056, n = 11) over percent/rate/price word problems (112, n = 5), which move to carousels and Stories. (3) Grad school Reels 25 to 32 s with the guess as answer tiles at frame 0 (avg watch 5.5 s, n = 4). No posting time changed: 21:00 is the weakest Reel slot two weeks running but carried every non-Quant Reel. Followers 22 (30 Nov) to 31 (7 Dec). Source: weekly review.

## 2 Dec 2026 (VP GMAT Prep, QD-approved)
- **Early follow line on GMAT-question Reels (7-day test):** the 10 s solving-time note now reads "Answer right after the timer. New question daily: @805scorelab." (passed as `note=` in each post script; build/reelkit.py default unchanged). Why: average watch time on our Reels is 4.7 to 16.0 s, while the only follow ask is the end card. This adds to the owner's 26 Nov follow-card decision and does not replace it: the end follow card stays, grad school Reels keep "Lock in your guess.", meme Reels unchanged, captions keep one ask. Reels already rendered (through 4 Dec) keep the old note. Read after 7 days: daily net followers per 1,000 Reel reach (baseline: +1 for 650 on 1 Dec, a single data point). Revert by removing the `note=` argument.

## 30 Nov 2026 (VP GMAT Prep, onboarded by the owner today)
- **VP takes over operations:** Pietro appointed a VP of GMAT Prep that runs the channel under its Operating Manual (Claude Docs) and HQ (artifact). Autopost tasks keep running unchanged; the VP may improve them without raising credit use and reports every change.
- **Story task prompt:** corrected the Reels task time it mentions (13:37 to 14:23 ET). Text only.
- **Follower count (VP, QD-reviewed):** the insights refresh now makes one extra call (followers_count, media_count), stores it as performance.json "account" and one row per ET day in docs/daily/followers.csv. Failures are logged and ignored; publishing is unaffected. Offline test: build/test_followers.py.
- **Audit of 45 posts published 21-30 Nov:** 41 OK, 4 WARN, 0 ERROR (docs/audits/2026-11-30.md). New rule: build/items/<id>.py must match what was published or be marked replaced; a stale item passes verify_math, so it proves nothing.

## 21 Nov 2026
- **Fully automatic (owner, 17:18 ET):** "Posts and reels are created daily and queued without the need of my approval. All is automated." This replaces the setup prompt's "nothing is queued without my yes". The automated gates (math verified in code, caption lint, render checks, rights note) are now the only review; a post that fails any gate is dropped and replaced, never queued.
- **Milestone (owner):** build all three formats (carousel, Reel, Story) before going live; then one of each published and confirmed on the profile before the daily cadence starts.
- **Reels audio (owner):** start with option (a), AI narrator (Kokoro af_heart) plus our own original score; A/B test option (b), silent with on-screen text plus score, and keep whichever performs better.
- **Audience:** global, US Eastern as the reference clock.
- **Identity:** handle @805scorelab, display name 805 Score Lab (assumed, owner may change), bio option 1:
  "Daily GMAT practice: Quant, Verbal, Data Insights. / Every post is a question with a worked answer. / Independent. Not affiliated with GMAC."
- **GitHub:** a standalone account, 805scorelab, owns the public repo 805scorelab/gmat-autopost (owner's choice over an org).
- **Cadence:** 2 carousels, 2 Reels, 1 Story a day; slots ET 07:30 story, 08:00 carousel, 12:30 reel, 18:00 carousel, 21:00 reel (hypotheses until Insights say otherwise).
- **Brand (owner, 17:31 ET):** adapt to the owner's "805" logo; videos on black. Owner gave editorial freedom ("choose
  the colours that grow fastest"). Result in docs/brand-system.md: forest/paper/mint feed grid, Montserrat + Inter,
  answer-bubble signature, black Reels and Stories with mint accents.
- **Meta assets (checked 17:40 ET):** business portfolio "805 Score Lab | GMAT Prep" (id 1704754697833557) owns the
  Facebook Page 805scorelab (id 1472099155984275) and the Instagram account @805scorelab (id 17841462777814941).
  Approver and owner: Pietro Cappellaro. Page bio rewritten to include "Independent. Not affiliated with GMAC."
- **Meta app (17:44 ET):** "805scorelab autopost", app id 2367026930725579, owned by the business portfolio, use case
  "Manage messaging and content on Instagram" (API setup with Unified login; Meta no longer offers Instagram-login setup
  to new apps). Development mode. Token type: system user access token, never expiring.
- **Token and self-test (17:53 ET):** system user 805scorelab-publisher (Admin) has full control of the Page, the app
  and @805scorelab. Never-expiring token with instagram_basic, instagram_content_publish, instagram_manage_comments,
  instagram_manage_insights, pages_read_engagement, pages_show_list, stored only as the repo secret IG_ACCESS_TOKEN.
  Self-test run 44958999959: PASS (resolved @805scorelab via the Page, container FINISHED, nothing posted). Live quota
  reads 100 posts per 24 h. Development-mode app publishes without App Review.
- **First live post (18:43 ET):** carousel 2026-11-21-c1 published as media 18108512654346487. GitHub's */10 cron
  window around 23:30 UTC never fired on this new repo, so the run was dispatched by hand 12 minutes late. Fix: the
  hourly sweep (which does fire) now waits inside the run for any post due within 62 minutes (publish.py --wait).
- **Duplicate carousel (owner, 19:14 ET):** 2026-11-21-c1 went out twice (18108512654346487 by the hand-dispatched
  run, 17891836164474720 by a scheduled run queued behind it). Cause: the queued run was checked out at the commit that
  triggered it, before the first run recorded the published_id; its own record then hit a rebase conflict and was
  lost while the run still showed green. Owner: "make sure to not post duplicates". Three guards added: (1) every run
  pulls the tip of main before publishing; (2) publish.py checks the account's recent media and refuses to publish a
  post whose caption is already live in the last 48 h; (3) recording never fails silently: on a conflict it re-applies
  the run's records onto the newest main, and fails the run loudly if it still cannot record. Owner deletes one copy.
- **Sunday 22 Nov queued (owner: "make sure for tomorrow the reels are scheduled and everything"):** full cadence.
  07:30 Story (3x + 5 = 20), 08:00 carousel DS drill (is x > y), 12:30 Reel voiced (up 20%, down 20%), 18:00 carousel
  CR weaken (bike lanes), 21:00 Reel silent (average trap). A/B: r1 voiced vs r2 silent. Grid: forest, paper, mint,
  forest, paper. Reel and Story paths proven by self-tests (containers FINISHED, nothing posted). The hourly run now
  publishes up to 3 due posts in one run, each at its minute.

## 21 Nov 2026, 19:44 ET (owner)
- **Voiceover on every Reel from now on.** The silent variant (option b) ends after the already-queued 22 Nov 21:00
  Reel; that one stays as it is. The A/B test is closed: voiced is the standard.
- **Music: "very bad", "very annoying".** The synthesised bed in build/score.py (FM e-piano arpeggio, detuned pad, pulse)
  is retired for every new Reel. Do not reuse it. The two Reels already queued for 22 Nov keep their music (owner: do not
  change them now). Next score must use real sampled instruments (an open SoundFont rendered offline), sparse and
  calm, no busy arpeggio, sitting clearly under the voice; until a new score passes the owner's ear, prefer less music.
- **Video quality must keep improving.** The owner will share samples from his other channels as references.
- **No approval needed (owner, 23:11 ET):** "Do not need my approval. Just go on and post then." The new music (score
  v1, sampled instruments) and every future post go out without waiting for him. Daily run: docs/daily/daily-run.md,
  run by a scheduled task every afternoon for the next day.

## 24 Nov 2026
- **Carousel pacing (owner OK, 12:31 ET):** since 23 Nov every carousel got "Application request limit reached"
  (code 4, subcode 2207051) on media_publish yet went live; the live-caption guard recorded each one instead of
  posting it twice. publish_carousel now spaces item containers 8 s apart and waits 20 s before media_publish; on a
  2207051 answer it waits 60 s and checks the profile before treating it as a failure. Reels and Stories unchanged.
- **Coverage through 31 Jan 2027 (owner, 12:32 ET):** "Make sure the schedule is set up until January 31st 2027."
  Scheduled tasks: daily Story 12:13 ET, daily carousels 12:41 ET, daily Reels 14:23 ET (each builds tomorrow), plus
  "805scorelab 3-day buffer" at 16:47 ET, which keeps today and the next 3 days fully queued so one failed run never
  leaves a gap. None of them has an end date. No daylight-saving change before 8 Mar 2027. The never-expiring token,
  the hourly publisher and daily commits (which keep GitHub's scheduled workflow active) need no renewal in this window.
- **Rate limit, root cause (24 Nov, 18:10 ET check):** pacing alone did not stop the 2207051 answer on the 18:00
  carousel (it still went live once and was recorded; run green). Likely cause: the insights refresh made one Graph call
  per metric per post (up to 360 calls) at the end of a publishing run, exhausting the development-mode app's hourly
  budget before the next carousel. Insights now use one call per post (20 posts) and run only when nothing is due
  within 3 hours.

## 26 Nov 2026 (owner, 19:37 ET)
- **Reels v2:** more animation ("more things going on"), a follow invite at the end, and real time to read and solve
  (about 20 seconds, not 3). Implemented: reel.py adds an ambient moving background, kinetic word-by-word subtitles
  (digits on screen), `think=` solving time with ticks; reelkit adds `timer`, `think_scene`, `follow_card`. Duration
  gate 20 to 90 s. Reference: build/posts/sample-v2-weighted.py. Standard in docs/daily/daily-run.md.
- **New content:** grad school (applications, schools, surprising facts) and memes, "anything that will help us grow".
  Weekly plan in docs/daily/daily-run.md section 0.5: 3 grad school Reels + 3 grad school carousels, 2 meme Reels + 2
  meme carousels per week; the rest GMAT. Facts are sourced on primary sources the same day; memes use only our own
  drawn formats (no copyrighted meme images, no real people). The bio's promise "every post is a question with a
  worked answer" no longer fits: the owner should update the Instagram bio by hand (the API can't).

## 28 Nov 2026 (owner, 20:17 ET)
- **Carousels v2:** "more graphics and more engaging". New build/graphics.py (our own SVG: icons, people grids, bars,
  number lines, Venn, tables, donuts, balance, steps, vs panels, big numbers, stickers, swipe hint) and v2 slides in
  parts.py (cover_v2, question_v2 with option tiles and "Comment your letter", trap_v2, visual_step, answer_v2,
  recap_v2, cta_v2). Every slide after the cover carries a graphic. Reference: build/posts/sample-v2-carousel.py.
- **Carousel v2 is the standard (owner, 20:21 ET):** "Love this. Make this the standard from now on."
- **Reels voice: EMMA (owner, 20:21 ET).** Kokoro-82M v1.0, voice bf_emma, speed 0.97, US English pronunciation,
  finishing EQ: 70 Hz high-pass and -1.5 dB at 7.2 kHz. Apache 2.0; narration stays labelled AI-generated. The owner's
  emma-voice-kit.zip (exact-match pipeline on onnxruntime) did not arrive in this chat and onnxruntime can't be
  installed here (package installs are off), so EMMA runs through our sherpa-onnx pipeline: same model, and the
  bf_emma style vector is identical (sherpa speaker id 21). A few words may differ slightly from the owner's other
  channel. af_heart is retired. Word check (wer 0) still applies to every line.
- **Solving time 10 s (owner, 20:32 ET):** "Give 10 seconds instead of 20." think_scene/think=10 for every question Reel (Verbal too); Reels target 35 to 60 s.

## 4 Dec 2026 (owner, 11:17 ET; approved proposals 1 to 4)
- **Mix:** 3 Reels + 1 carousel + 1 Story a day from Mon 7 Dec (days already queued stay as they are). Data: Reels median
  reach 194 vs carousels 4. The 18:00 carousel becomes an 18:00 Reel (id <date>-r3).
- **Retention:** Reels 25 to 40 s; promise in the first 2 s; answer right after the 10 s timer, then the trick; more
  "GMAT trick" topics (our best Reel was the 1 + 2 + ... + 50 trick: reach 486).
- **Weekly review:** a scheduled task every Monday reads the Insights and adjusts topics, Reel length and slot use,
  writes docs/plans/weekly/<date>.md and reports to the owner.
- **Trial Reels:** the 18:00 Reel is a trial Reel (trial_params, graduation SS_PERFORMANCE; supported by the Content
  Publishing API since Dec 2025). Fallback to a normal Reel if Meta refuses it.

## 5 Dec 2026 (owner, 09:37 ET)
- **Voice back to the original:** "change the voice back to the one we used before". Narrator is Kokoro v1.0 af_heart,
  speed 0.9, US English, no EMMA EQ (build/voice.py). EMMA (bf_emma) is retired; queued Reels narrated by EMMA are
  rebuilt with af_heart. The 10 s timer, v2 style, retention rules and everything else stay.

## 10 Dec 2026 (owner, 21:39 ET)
- **Voice: heart.** "go back to use the voice heart for the reels": af_heart, speed 0.9, no extra EQ. Already the
  setting since 5 Dec (build/voice.py); confirmed, and the stale EMMA wording removed from its docstring.
- **A daily experiment Reel.** "we are not gaining traction nor followers so let's add a trial reel posted each day with
  which you will experiment". Meta refused trial_params on every trial Reel 7 to 10 Dec (the publisher fell back to a
  normal Reel each time), so the 18:00 Reel (r3) becomes the daily experiment: one variable at a time against the
  12:30 control, logged in docs/daily/experiments.md and judged by the Monday review. Followers 22 (30 Nov) to 34 (10 Dec).

## 13 Dec 2026 (owner, 17:34 ET)
- **Reel v3 is the standard for every video from now on.** The owner sent a benchmark standard (editing, motion,
  sound, timing, QC; this channel keeps its own colours and fonts), asked for a prototype before any batch work, then
  approved it: "Make this the standard from all the videos posted from now on." Engine: build/reel3.py with
  build/brand.json (colours by role, fonts, narrator lock, render_version 3.0.0) and build/sfx3.py. Rules are in
  docs/daily/daily-run.md section 3 ("Reels: v3 standard"). The v2 engine (reel.py, reelkit.py) is retired for new Reels.
- Every queued Reel from 13 Dec 21:00 ET onward was rebuilt in v3 under the same id, slot and grid position.
  13 Dec r3 (18:00 ET) posted in v2: it was due 26 minutes after the approval.
- Kept from earlier owner decisions, which outrank the benchmark where they differ: the 10 s solving timer (QC lets
  the countdown off the 1.2 s silence rule), the answer right after the timer (the "lock" scene comes there, not at
  the very end), the af_heart voice, the daily experiment Reel.
- Music: the licensed library is not reachable from the build machine, so the composed score v1 bed is used (the
  standard's fallback). Covers carry the series name and a stable episode number (docs/daily/series-episodes.json).
- A change to brand.json "render_version" re-renders every queued, unpublished v3 Reel (build/rerender.py, run by
  the daily Reels task). requirements.txt added.

## 14 Dec 2026 (owner, 05:21 ET)
- "Make sure this is the standard for every video posted from now on." v3 is now enforced in code, not only in docs:
  publish.py holds any Reel whose render_version is not 3.x; check_manifest.py fails on a queued non-v3 Reel;
  schedule.py refuses a Reel without a passed v3 QC report; build/reel.py (v2) stops with an error.
  Status at the time: 13 Dec 21:00 ET was the first v3 Reel to post; all 9 queued Reels (14 to 16 Dec) are v3.

## 16 Dec 2026 (Reels task, no owner decision)
- The v3 countdown scene gains an optional `cols: 1` (one full-width choice per row, font shrinks to fit) for Verbal
  questions, whose choices were cut off in the 2-column tiles. Default stays 2 columns, so every queued and earlier
  script renders unchanged; render_version not bumped. First used by 2026-12-17-r3.

## 17 Dec 2026 (Reels task, no owner decision)
- Three engine fixes in build/reel3.py, found on the stills of the 18 Dec Reels. They affected every v3 Reel since 13 Dec:
  (1) the outro's "Following" button drew a missing-glyph box (Montserrat has no check mark): the tick is now drawn as
  a line; (2) frame 0 was blank because the first scene faded in over 0.45 s, against the "on screen at frame 0" rule:
  the first scene now appears at full strength; (3) caption words without ascenders ("x", "one", "over") sat raised
  above the line because each word sprite was cropped to its own ink: all words now share one top, so one baseline.
  render_version is NOT bumped: the two Reels due tonight (17 Dec r3 18:00, r2 21:00) keep their renders rather than
  being re-rendered hours before posting; every Reel built from 18 Dec on has the fixes.
- Two opt-in knobs, default unchanged (existing scripts render the same): equation scene `big` (size of the last
  line, default 118 px) and main(..., cover_px=120) (cover title size). First used by the 18 Dec r3 experiment
  (big-number first frame and cover).
- 18 Dec had nothing queued again: the 12:13 ET Story and 12:41 ET carousel tasks left no s1 or c1 for the second
  day running (no commits, no posts.json entries), so this task built all 5.
- build/reel3.py episode_for: an unreadable docs/daily/series-episodes.json now stops the render instead of starting
  an empty book. Two 18 Dec renders run at once wiped the file this way; it was restored from git before queueing.
  Render Reels one at a time, or pre-assign episode numbers before rendering in parallel.

## 18 Dec 2026 (Reels task, no owner decision)
- build/reel3.py Sprite: the italic shear on emphasis caption words pivoted on the sprite centre, which pushed each
  emphasis word's baseline about 16 px into the gap before it ("the same." read as "thesame."). It now pivots on the
  baseline. render_version NOT bumped (tonight's 18 Dec r3 and r2 keep their renders); every Reel built from 19 Dec on
  has the fix.
- 19 Dec had nothing queued for the third day running: the 12:13 ET Story and 12:41 ET carousel tasks left no s1 or
  c1, so this task built all 5. Those two scheduled tasks need checking.

## 19 Dec 2026 (Reels task, no owner decision)
- build/reel3.py: (1) italic emphasis caption words now reserve the width of their lean (0.18 x ink height) in their
  advance, so the next word keeps its gap ("busy month." rendered as "busymonth." on the first 20 Dec stills; the
  18 Dec pivot fix had left the right side leaning into the space). (2) Opt-in knobs, defaults unchanged:
  render/main `caption_px` (body caption size, default 84) and `caption_words` (most words per caption phrase,
  default 7), first used by the 20 Dec r3 experiment (104 px, 3 words); chat scene `t0` (start of the first message,
  default 0.35; negative puts a hook bubble on screen at frame 0), first used by 20 Dec r2.
  render_version NOT bumped: tonight's 19 Dec r3 and r2 keep their renders; every Reel built from 20 Dec on has (1).
- 20 Dec had nothing queued for the fourth day running: the 12:13 ET Story and 12:41 ET carousel tasks left no s1 or
  c1, so this task built all 5. Those two scheduled tasks need checking by the owner.

## 19 Dec 2026 (owner: Master Prompt V7.1, permanent)
- The owner adopted Master Prompt V7.1 permanently for studio productions. Procedure: docs/studio/README.md
  (concept first, creative-distance check against the last five productions, three directions, art direction before
  code, tests A to E, both 100-point frameworks with unchanged weights, plateau rule, audience database, delivery package).
- Percent video: 07B (14.27 s) is the preferred candidate (owner scores 89 viral / 82 production); 07A (15.8 s) is
  kept. No further major revision unless a material defect is found. 07B final checks passed (docs/studio/sample-07-v68.md).
- The daily automated v3 Reels are unchanged: every posted video stays a v3 Reel until the owner approves a studio
  format for publishing. Nothing from the studio is posted without the owner's authorization.
- New reusable studio kit: build/studio/kit (anti-aliased geometry for any circle size, lit spheres, bevelled blocks,
  bloom, variable-weight kinetic type and captions, procedural sound identity, one production runner with QC).
  Registry docs/studio/productions.json + kit/distance.py; audience database docs/studio/audience-db.csv.
- build/voice.py: PRONOUNCE map (synthesiser spelling only; the word check still uses the script's words). Kokoro
  dropped "centimeters" in every take; "centi-meters" is spoken and heard correctly. Affects no queued Reel.
- Ten concepts ranked (docs/studio/concepts-v71.md, maths in build/studio/concepts_v71.py); motion tests for the top
  three: rope around the Earth, 23 birthdays, both averages rise. Not queued.

## 19 Dec 2026 (owner: Master Prompt V7.7, permanent)
- V7.7 adopted permanently for studio productions (docs/studio/README.md, V7.7 section).
- The three V7.1 tests were development renders; rebuilt as complete productions (studio-v77-rope, -averages,
  -birthday; build/studio/*_v77.py). Not queued; nothing posted.
- Kit: encoder now converts sRGB to BT.709 and tags the stream (before, untagged BT.601-matrix output could shift
  colours in players that assume BT.709); globe.py (textured spheres, original stylised Earth); cta_block; motion-test
  windows in the runner; final-mix transcription in av.audio_review. voice.norm reads the recogniser's "π" as "pi".

## 19 Dec 2026 (owner: Master Prompt V8.1, permanent)
- V8.1 adopted (docs/studio/README.md). Owner scores of the V7.7 set: rope 90/86 (new benchmark), birthday 88/84,
  averages 87/84. V7.7 versions kept unchanged; refinements rendered as studio-v81-rope, -birthday, -averages.
- New: averages alternative test ("nobody improved", combined average 60); ten new concepts (concepts_v81.py) and
  concept tests for pizza, Monty Hall (100 doors) and the potato paradox. Nothing queued or posted.

## 20 Dec 2026 (owner: Master Prompt V8.4, permanent)
- V8.4 adopted. Owner scores: rope 92/87 (benchmark), birthday 88/84, averages 87/84 (kept as publication candidates
  pending a human listen); pizza 83, Monty 82, averages-alt 81, potato 74 (development renders).
- Completed as stage C productions: studio-v84-pizza, -monty, -averages-alt, -potato (build/studio/*_v84.py).
  Not queued; nothing posted. voice.py: "averages" spoken via "ave-ridges" (synthesiser only); the word check
  reads "12.5" as "twelve and a half" and "per cent" as "percent".

## 20 Dec 2026 (owner: V8.5 Artistic Development Directive, Master Prompt V9.1, permanent)
- V9.1 adopted (V9.0 referenced, not supplied). Owner scores after V8.4: rope 92/87 (benchmark), birthday 88/84,
  averages 87/84, pizza 88/85, Monty 86/84, potato 83/79, averages-alt 80/77.
- Rendered studio-v85-pizza, -monty, -potato, -averages-alt (build/studio/*_v85.py); V8.4 kept. Report:
  docs/studio/v85-report.md. Nothing queued or posted.
- Interface safety is now a delivery check (av.ig_overlay, safe text area x 60-950, y 220-1500). V8.4 and the V8.1
  rope, birthday and averages renders fail it and need a relayout before any publication.
- av.finish trims or pads the mix to the exact video length. New kit: warp.py (area-preserving polar warp),
  space.py (perspective camera, textured quads).

## 20 Dec 2026 (Reels task, no owner decision)
- build/voice.py PRONOUNCE: "zeros" is spoken via "zee-rows" (synthesiser only; the word check still uses the
  script's words). Kokoro dropped "zeros" in every take. Affects no queued Reel.
- A trap chat as the LAST beat shows only about 2.2 s before the outro card covers it, so a third bubble (popping
  3.0 s in) is never seen. Keep a last-beat chat to 2 bubbles with chat `t0` 0, or move it earlier. Found on the
  21 Dec r1 and r3 stills; earlier Reels with 3-bubble closing chats were affected the same way.
- docs/plans/2026-12.md labelled "Next position: 104 (forest)"; by (forest, paper, mint)[(pos-1) % 3] 104 is
  paper. The 21 Dec posts follow the rule (c1 104 paper, r1 105 mint, r2 106 forest, r3 cover mint); label corrected.
- 21 Dec had nothing queued for the fifth day running: the 12:13 ET Story and 12:41 ET carousel tasks left no s1
  or c1, so this task built all 5. Those two scheduled tasks need checking by the owner.

## 20 Dec 2026 (owner: V8.6 directive under Master Prompt V9.5, permanent)
- V9.5 adopted. Owner scores of V8.5: pizza 90/86, Monty 87/82, potato 85/81, averages-alt 83/79; signatures pizza
  91, potato 85, Monty 84. The V8.6 text received ends inside section 7.
- Material defect fixed: averages-alt v85 printed spring-animated averages (B 52, A 77). Displayed numbers now come
  only from the data model; decorative motion never feeds a number (kit/integrity.py, audit_numbers.py; every render
  is audited). Audit of all completed productions: only averages-alt v85 affected.
- Rendered studio-v86-pizza, -monty, -potato-a, -potato-b (selected), -averages-alt. Report: docs/studio/v86-report.md.
  Nothing queued or posted.
- av.finish fails a render above -1 dBTP after limiting.

## 21 Dec 2026 (owner: V8.7 directive under Master Prompt V9.9, permanent)
- V9.9 adopted. Owner scores of V8.6: Monty 88/86 (cascade test 90), pizza 87/84, potato B 83/78, A 82/77,
  averages-alt 82/79.
- Rendered studio-v87-monty, -pizza, -potato-c (hybrid). Averages-alt not developed (opportunity cost); original
  averages V8.1 and v86 alternative preserved. Report: docs/studio/v87-report.md. Nothing queued or posted.
- No invented audience behaviour in any film ("Would you guess 99 kg?" replaces "Most people guess 99 kg").

## 21 Dec 2026 (owner: V8.7 final release gate and V9.0 portfolio, under Master Prompt V10.1)
- V10.1 adopted. Owner scores of V8.7: pizza 92/88, Monty 91/89, potato C 89/84. Creative stopping point reached for
  all three: no redesigns. Limited corrections (studio-v87b-*): Monty host-rule contrast plate, pizza pi/4 note size,
  potato percentage-point wording. Release gate: docs/studio/v87-release-gate.md. Release candidates, unpublished.
- Hash discrepancy: the hashes quoted in the directive do not match the local v87 files; compare downloaded copies.
- Averages-alt: no further work; v86 verified clean; original Averages V8.1 preferred.
- V9.0 portfolio: complete film studio-v90-penny (The Penny That Doubles); signature tests for the Average Speed
  Trap and the Double Discount. docs/studio/v90-portfolio.md; benchmark library docs/studio/benchmarks.md.

## 21 Dec 2026 (owner: Master Prompt V10.5, permanent; received text truncated in section 10)
- Applied to the penny film as a limited revision, studio-v90b-penny (sha256 b18a0ba501c60f790497e7d1057a57689940d237915b3bea8970d34b76b9324d); v90 kept:
  original premium cent (no real coin design reproduced), cylinder-shaded stack, the $1,000,000 drawn as 100 bundles of
  $10,000, a live scale bar to day 27 (then the 152 km line), "The camera zooms out to keep the top in view.", and "A
  thought experiment: no real stack could stand this tall." Model and narration unchanged; final-mix transcript exact.
- Noted against V10.5 s.4: the Double Discount and Average Speed signature tests are still close to conventional
  diagrams (ruler/bar, clock/ribbon); their next round must find an original mechanism and hero asset.

## 21 Dec 2026 (owner: Master Prompt V10.8 single-video workflow; penny directive V9.1)
- One deliverable per cycle: studio-v91-penny.mp4 only (sha256 1f5e1866d00cd35a9f566afbff2f9c5ed65dcbc9463ed88f0d5f00dee9f920e2). Redesigned: premium cash pyramid and original
  cent, clone-doubling mechanism, persistent $1M gauge (1.05% on day 20, crossing on day 27), the Earth as the ground at
  every scale with a planetary finale (1,632 km; theoretical; width not to scale), copper sound design.
  Internal QC: 0 collisions, 0 integrity findings, -14.0 LUFS, -2.1 dBTP, final-mix WER 0. Not queued.

## 21 Dec 2026 (owner: penny directive V9.2 under Master Prompt V11.3; single-video rule)
- Delivered only studio-v92-penny.mp4 (sha256 6c54b3329feb0a9ce44337c123a2335740b66c0ec5e1b45a7e2b6dd8b8288828). New mechanism: the $1,000,000 converted into the same unit (a
  152 km stack of cents) stands beside the penny stack on one scale; days 1-6 as falling coins, later days as blocks as tall
  as everything before; day-20 glance up the million tower (1.05%); day-27 crossing; original city, cloud, mountain and
  planet environments at true heights; both stacks on the planet at the end. Internal QC: 0 collisions, 0 integrity
  findings, -14.0 LUFS, -2.0 dBTP, final-mix WER 0. Not queued.

## 21 Dec 2026: Penny v93 (directive V9.3, Master Prompt V11.9)
- build/studio/penny_v93.py renders studio-v93-penny.mp4 (studio only; not queued, not posted).
- New mechanism: one stack; each day the whole stack is copied and swung over its own top on a hinge, landing on itself,
  plus one coin (copy = previous total, so the payment = all before + 1 cent; asserted in code). The second column is gone.
- Opening: a monumental original cash wall vs one penny; "$1 million now." / "Or a penny that doubles daily for 30 days?",
  "You keep every payment."; first day at ~1.7 s.
- The million is a fixed gold 152 km altitude line with an off-screen indicator; day 20 glance (1.05%); day 27 crossing
  instant solved in code from the swing geometry; HUD day starts are set from beat starts (day 27 HUD and caption agree).
- Finale on the kit.globe stylised Earth with 152 km and 1,632 km altitude rings; CTA on a soft vignette (no box).
- QC: 18.2 s, -14.0 LUFS, -2.1 dBTP, 0 text collisions, 0 integrity findings, 0 numeric mismatches.

## 21 Dec 2026: Penny v95 (directive V9.5, Master Prompt V13.6)
- build/studio/penny_v95.py renders studio-v95-penny.mp4 (studio only; not queued, not posted). v94 mosaic mechanism kept.
- Three principal changes: (1) no flat copper: below 44 px per cent the mosaic shows grouped coin tokens (power-of-two
  blocks, log-periodic), the million shows grouped notes; (2) day 27 is a cascade of flipping cents whose HUD counter is
  the copper area landed (8,192 x rows - 1 cents), so it reads $1,000,000 exactly as the front crosses the top of the
  million; the million's border breaks and it stays on screen as a dashed green reference; "DAY 27 / THE PENNY WINS.";
  (3) finale: the mosaic folds back along its own sheets (days 30 to 21), lands as a footprint and rises in ten
  doublings into the theoretical stack on a re-inked muted Earth, then the camera withdraws to the whole planet as the
  light moves: "1,632 km of pennies", "about a quarter of Earth's radius" (1,632 / 6,371 = 0.256, asserted).
- Value-to-area correction: "area = dollar value" replaces "notes laid flat, same scale". The million field is
  8,192 x 12,207.03 cells (exactly 100,000,000 cents; asserted to be covered only on day 27).
- Opening: two-layer fan of original notes with a $1,000,000 strap, a small penny tossed from frame 0.
- QC: 18.7 s, -14.0 LUFS, -1.9 dBTP, 0 collisions, 0 numeric mismatches, 0 integrity findings, no static intervals,
  final-mix WER 0.035; crossing SFX lowered so "it passes a million" stays intelligible.

## 21 Dec 2026: Penny v96 (directive V9.6, Master Prompt V14.0)
- build/studio/penny_v96.py renders studio-v96-penny.mp4 (studio only; not queued, not posted).
- Math state machine: completed totals change only when a payment has fully landed; during day 27 the moving value is
  labelled "running total" (copper area landed, integer cents) and the completed $1,342,177.27 pops when the cascade
  ends. "DAY 27 / THE PENNY WINS." lives in the HUD, fires at the model threshold (running total >= $1,000,000, front
  at the top of the million) and holds through day 29; the big centre headline and border shards are gone.
- Days 2-19 filmed as a tilted 2.5D coin landscape (perspective warp), flattening for the day-20 comparison; grouped
  tokens carry a legend ("each coin drawn = n pennies", n = token block area).
- Finale: fold, rise, then the whole globe with Earth's radius drawn to the same scale in quarters (6,371 km); stack
  1,632 km = about a quarter (0.256, asserted). Qualifications at 30 px: "Theoretical stacks: 1.52 mm per penny." /
  "Heights to scale, widths exaggerated." Penny thickness checked against the US Mint specification (1.52 mm).
- Narration B5 shortened to "Day thirty: over ten million." Duration 16.4 s.
- QC: -14.0 LUFS, -1.5 dBTP, 0 collisions, 0 numeric mismatches, 0 integrity findings, no static intervals, final-mix
  WER 0.039, H.264 High bt709 1080x1920 30 fps, AAC LC 48 kHz stereo.

## 21 Dec 2026: Penny v97 (directive V9.7, Master Prompt V14.7)
- build/studio/penny_v97.py renders studio-v97-penny.mp4 (studio only; not queued, not posted).
- Payment state machine: A previous completed day (settled coins = C(n-1)); B the incoming payment, built apart from
  the balance (days 2-10: the copy rises beside it, its one new cent drops in, a "+N pennies" tag, HUD
  "incoming +$x"; later days: one sheet), not counted; C at L[n] it joins and the HUD shows C(n). The per-frame check
  asserts settled coins = completed total and HUD = model (0 mismatches). The old sheet-lands-then-coin-drops window
  (extra countable coins under an unchanged total) is gone.
- Camera transitions interpolate the origin corner on screen, removing the day-20 swing through enlarged notes.
- Each day's block carries its own patina (newest brightest) and a landing light wave.
- "THE PENNY WINS." only on day 27 (threshold to just after completion); days 28-30 show "n times the million"
  (2.68, 5.37, 10.74); day 30 holds 1 s with "10.74 times the million".
- Finale: the day-30 coins travel row by row (million first, copper accelerating) into the two stacks on the Earth,
  turning edge-on as they settle; radius comparison kept.
- Re-engraved banknote (intaglio hairlines, rosette chain, slender numerals); background without cloudy noise
  (engraved navy, faint rosette, fine grain only); field washed toward emerald.
- QC: 16.4 s, -14.0 LUFS, -2.0 dBTP, 0 collisions, 0 numeric mismatches, 0 integrity findings, no static intervals,
  final-mix WER 0.039.

## 22 Dec 2026: Penny v98 (directive V9.8, Master Prompt V15.4)
- build/studio/penny_v98.py renders studio-v98-penny.mp4 (studio only; not queued, not posted). Reuses v97 art.
- The rectangular mosaic is gone. Growth is a copper sunflower: coin k on a Vogel spiral at radius sqrt(k n / pi),
  angle k x 137.5 degrees; disc area = value (1 unit = 1 cent), so each day's payment is a new outer ring equal in area
  to everything inside. Exactly C(n) coins, no empty cell. Grouped coins (4^m pennies) are labelled.
- The million is a concentric disc of 100,000,000 units (radius 5,641.9), textured with the notes; area = dollar value.
  Copper radius / million radius: 0.102 on day 20, 1.159 on day 27, 3.277 on day 30 (asserted).
- State machine kept: the next payment waits as a separate ring outside the disc ("next payment: +N pennies", HUD
  "Day n total" / "next payment: +$x") and closes onto the disc at L[n]. Day 27: an inward storm of coins; the landing
  front sets the running total (floor(pi r^2)); "THE PENNY WINS." fires as the front crosses the ring. After that:
  "n times the million".
- Opening: the fan of notes opens into a full rosette around the cent, then the camera dives into the cent (coin 0).
- Finale: the disc moves aside and unwinds in payment order (centre first, day 30's half last) into the copper stack,
  whose height is proportional to the cents that have arrived; the million's disc becomes the 152 km stack; then the
  globe with Earth's radius to scale. Qualifications at 32 px.
- QC: 16.4 s, -14.0 LUFS, -1.3 dBTP, 0 collisions, 0 numeric mismatches (HUD = model, settled coins = completed total
  every frame), 0 integrity findings, no static intervals, final-mix WER 0.02.

## 22 Dec 2026: Penny v99 (directive V9.9, Master Prompt V15.7)
- build/studio/penny_v99.py renders studio-v99-penny.mp4 (studio only; not queued, not posted). v98 circular
  architecture kept.
- Four payment states from one shared function (closing()): A completed ("Day n total"); B the next payment orbits
  apart with gold-rimmed coins ("next payment"); C each coin joins as it lands and the HUD shows a labelled running total
  of exactly the joined cents ("Day n+1 / running total / day n+1 payment joining"); D the completed day. The per-frame
  check compares the HUD with the same model (0 mismatches).
- Grouped coins: the outermost drawn coin is sized to its residual value; each whole disc gets an exact rim at
  r = R x sqrt(V / 1,000,000); label "area = dollar value (whole discs)".
- Finale: the finished disc stays whole and unspools from its edge as one continuous ribbon of coins that curls onto the
  top of the stack (height = cents arrived); the million's disc folds into its 152 km stack first. Qualifications
  appear during the build; radius and 152 km labels at 34 px.
- Opening question stays until the first state appears.
- QC: 16.4 s, -14.0 LUFS, -2.0 dBTP, 0 collisions, 0 numeric mismatches, 0 integrity findings, no static intervals.

## 22 Dec 2026: Penny v100 (directive V10.0, Master Prompt V15.9), publication candidate
- build/studio/penny_v100.py renders studio-v100-penny.mp4 (studio only; not queued, not posted). v99 kept.
- Captions: the day-27 line now covers days 28-29 ("it passes a million, and keeps doubling"); B5 "Day thirty: over
  ten million." is followed by a 1.25 s silent hold, so the stack and the globe land before the CTA (CTA at 16.0 s,
  globe established 15.3 s).
- Incoming payments wait further out (min 1.9 units) and are drawn lighter, translucent and gold-rimmed until each coin
  joins; the running total counts exactly the joined cents.
- After the crossing the million is a translucent veil (26%) with an engraved double contour; the copper stays visible.
- Unspool terminal phase: the last of the disc travels to the top of the stack and merges (no dangling tail).
- Dive: procedural engraving takes over earlier, so the enlarged note never pixelates.
- Finale keeps moving under the CTA (the planet turns). Duration 18.8 s (CTA delay and the caption fix added time).
- QC: -14.1 LUFS, -1.4 dBTP, 0 collisions, 0 numeric mismatches, 0 integrity findings, no static intervals,
  final-mix WER 0.038 (the transcript reads "Day 20, about 1% of a million"; the narration says "the million").

## 22 Dec 2026: Penny v101 (directive V10.1, Master Prompt V16.4), release master
- build/studio/penny_v101.py renders studio-v101-penny.mp4 (studio only; not queued, not posted). v100 locked.
- Coins no longer overlap (spiral offset k + 0.6, drawn 0.95 units wide); incoming coins keep their gold-rimmed look
  until the same event that adds them to the running total.
- The 1.05% note leaves when day 21's payment starts (day 20 holds 1.0 s; day 21's window 0.32 s).
- Days 28-30 arrive like day 27, as a growing rim with a labelled running total (floor(pi r^2)); no detached outer
  rings; the camera fits each new disc with a 10% margin (no cropping).
- Stack terminal: arriving coins settle at the full stack width and coin thickness; the last coins tighten onto the top.
- Ending tightened (hold 0.85 s; unspool 0.8 s; globe pull 0.95 s); 18.3 s (the longer day-27 line and the
  post-revelation hold account for the time over 17.5 s).
- QC: -14.1 LUFS, -1.9 dBTP, 0 collisions, 0 numeric mismatches, 0 integrity findings, no static intervals.

## 22 Dec 2026: Penny v102 (directive V10.2, Master Prompt V16.6), final publication master
- build/studio/penny_v102.py renders studio-v102-penny.mp4 (studio only; not queued, not posted). v101 locked.
- Root cause of the "pixelated" banknote field found and fixed: the note texture was sampled through a float32
  coordinate offset (+1e6), which quantised each note into ~16 steps. Coordinates are now float64; the field is crisp
  at every scale. (Lesson for the kit: never add large offsets to float32 texture coordinates.)
- Regrouping no longer fades both coin levels at once (the disc stayed opaque).
- Grouped coins labelled "each coin drawn = about N pennies"; HUD balances stay exact.
- Camera for days 20-26 fits the million and the waiting payment; the shared scale widens smoothly into day 27.
- Day-27 line: "it passes a million. Each payment still doubles." (payments double; the balance is 2^n - 1).
- Ribbon coins tumble and turn edge-on only as they settle (no tube look). Ending tightened; 18.35 s.
- QC: -14.1 LUFS, -1.9 dBTP, 0 collisions, 0 numeric mismatches, 0 integrity findings, no static intervals.

## 22 Dec 2026: Penny v103 (directive V10.3, Master Prompt V16.8), definitive release master
- build/studio/penny_v103.py renders studio-v103-penny.mp4 (studio only; not queued, not posted). It imports v102
  (locked) and replaces three parts only.
- Material: inside the million the repeated note grid is replaced by one continuous engraved guilloche (two shallow
  log-spiral families, rosette-waved, self-similar under zoom: no tiles, no seams, no pixelation) with a key light and
  vignette (kit/engrave.py). Notes stay where they are small and read as notes (opening, days 20-26).
- Terminal transformation: no ribbon. Coins leave in 16 compact patches (outer band first, the disc stays whole); each
  gathers into a rigid roll (coins turn edge-on, constant thickness), flies on a curve while rotating upright and docks
  where its share begins (kit/rigid.py). New per-frame check: disc + rolls in flight + stack = 1,073,741,823 cents.
- Typography: qualifiers in a left column (36/34 px) from the build to the end; results beside the stack top
  ("1,632 km" 62 px, "about a quarter of Earth's radius" gold 38 px); 152 km and Earth's radius labels 38 px; finale
  text drawn after the HUD shading band. Days 29-30 framed at 1.2 x the day-30 radius (shared scale).
- Benchmark knowledge recorded in docs/studio/benchmark-penny.md. No publication schedule activated for this channel.

## 22 Dec 2026: 805 Score Lab constitution V1.0, full autonomy (owner)
- Owner: the creative development phase is complete; The Penny That Doubles V10.3 is the permanent minimum benchmark;
  3 original videos a day; "Make it so there is no need for my approval anymore. All should be autonomous from now
  on." and "an email ... only in case of emergency". Durable configuration: docs/studio/constitution.md (outranks
  older studio and Reel rules).
- Publisher: a Reel is published only with a passed benchmark approval (build/studio/gate.py). The v3 quiz Reels are
  retired; the queued ones are held forever.
- First film: sl-penny-v104 (V10.3 with all text inside Instagram's safe areas, designed cover, search-first caption),
  queued 22 Dec 18:00 ET.
- Story every day in the new premium static style (build/studio/story_studio.py), GMAT and master's applications.
- Captions: hook with the main search phrase, 3-5 specific hashtags (Instagram cap 5 since Dec 2025).
- Production moves to the scheduled task "805 Score Lab Studio" (3 runs a day). "Daily Reels" is still on (turning it off needs the owner): it builds only missing Stories and carousels and no Reels, so the two do not duplicate.

## 23 Dec 2026: quality floor 80, aim 90 (owner)
- A blind independent reviewer scored V10.3 itself 90/100 (docs/studio/reviews/calibration-studio-v104-penny.json), so
  the 98 floor could never be met. Owner: "Lower the accepted standard to 80/100 but always aim for 90 or more."
  gate.py and publish.py now pass a film at 80+; "regression_vs_v103" is informational. Productions still aim at 90+.
- Publisher: a scheduled run that fires stays up to 4 h, so GitHub's dropped cron runs no longer delay posts by hours
  (23 Dec Story and carousel went out 5 h late).

## 31 Dec 2026: clean covers for films and carousels (owner)
- Owner: "better, cleaner covers". The old film covers put up to six lines of text on two dark plates over a busy film
  frame; the old carousel covers had a chip, a sticker, a sentence, a page count and "Swipe" twice.
- **Films:** build/studio/film_cover.py make(): one title (2 to 6 words, Montserrat 800, 100 px or more, at most 3 lines),
  one object (cut out of the finished film without any film text, or drawn), a flat forest, navy or black ground that
  differs from the previous film's, and the handle. No plates, subtitles, HUD numbers or film background. schedule.py
  refuses a film whose cover was not made there. This replaces every older cover instruction, including "see
  penny_cover.py" in the scheduled task's prompt.
- **Carousels:** parts.cover_v3(hook, visual): a hook of 2 to 6 words and one big picture; the frame adds the series
  name, handle and one arrow. cover_v2 is retired and raises an error. Applies to every carousel, including university
  and product ones. Inner slides are unchanged.
- Applied to the unpublished queue: sl-benford-v1, sl-ladder-v1, 2027-01-01-c1. Published posts are not touched.
- Bug fixed in build/brand.py: fonts are now embedded in the page. Chrome does not load file:// fonts there, so on a
  machine without Montserrat installed the headlines were silently drawn in a serif; rendering now stops instead.

## 31 Dec 2026: carousels keep the old covers (owner, 08:32 ET)
- Owner: "I love the new covers - for the carosuels keep the old covers tough". Films keep the clean cover standard
  (film_cover.py). Every carousel, including university and product ones, uses the earlier cover, parts.cover_v2 (chip,
  hook, graphic teaser, swipe hint, header rule and page count). This replaces the "Carousels" line of the clean covers
  entry above; cover_v3 is removed.
- Applied to the queue: 2027-01-01-c1 and 2027-01-02-c1. Embedded fonts stay.
