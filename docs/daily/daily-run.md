# Daily run: write, check and queue tomorrow's 5 posts (fully automatic)

The owner (Pietro Cappellaro) decided on 21 Nov 2026 that posts are created and queued daily with no approval step.
The checks below are the only review. A post that fails any check is rewritten or replaced, never queued as-is.
Read `docs/decisions-log.md` first: anything newer there outranks this file.

## 0. Setup (fresh session)
1. Attach the repo with push access (`add_repo` owner 805scorelab, repo gmat-autopost, access push), clone it with
   `--depth 1`, and `git pull --rebase` before any push. Never force-push main.
2. `bash build/setup_voice.sh && source ~/voice-tools/env.sh` (narrator, word check, SoundFont, renderer).
3. Health check: `gh api repos/805scorelab/gmat-autopost/actions/runs?per_page=15`; read `posts.json` for
   `api_block`, `duplicate_published_ids`, posts with `attempts >= 1`, and anything overdue. If `api_block` is set,
   queue nothing new and tell the owner plainly: only he can clear Meta's checkpoint.

## 0.5 Weekly content plan (from Mon 7 Dec 2026; owner, 4 Dec: 3 Reels + 1 carousel a day)
Insights 23 Nov to 3 Dec: Reels median reach 194, carousels 4; average watch about 11 s; best Reel a math trick with
a curiosity hook. So the day is now: 07:30 Story, **08:00 carousel c1**, **12:30 Reel r1**, **18:00 TRIAL Reel r3**,
**21:00 Reel r2**. No 18:00 carousel (c2) from 7 Dec.
| Day | 08:00 carousel c1 | 12:30 Reel r1 | 18:00 trial Reel r3 | 21:00 Reel r2 |
|---|---|---|---|---|
| Mon | Quant/DI | GMAT trick | GMAT trick (new hook test) | **Grad school** |
| Tue | Verbal | GMAT trick | GMAT trick (new hook test) | GMAT trick |
| Wed | **Grad school** | GMAT trick | GMAT trick (new hook test) | **Meme** |
| Thu | Quant/DI | GMAT trick | Verbal question | **Grad school** |
| Fri | Verbal | GMAT trick | GMAT trick (new hook test) | GMAT trick |
| Sat | **Grad school** | GMAT trick | GMAT trick (new hook test) | **Grad school** |
| Sun | Quant/DI | GMAT trick | Verbal question | **Meme** |
"GMAT trick": a question with a fast method (mental math, patterns, shortcuts, estimation, smart number picking),
the format of our best Reel so far. Stories stay the daily GMAT quiz.

**Weekly review 7 Dec (from Thu 10 Dec; plan docs/plans/weekly/2026-12-07.md):**
1. Memes are 2 Reels a week (Wed, Sun 21:00), back to the owner's 26 Nov count: meme Reels median reach 114 (n = 3)
   vs GMAT Quant 256.5 (n = 16, 6 over 1,000). Tue and Fri 18:00 trials are GMAT trick hook tests; Tue and Fri 21:00
   are GMAT tricks (tests whether 21:00 is weak by slot or by topic).
2. GMAT trick topics: prefer number properties, counting, digit patterns, last digits, remainders, averages and
   short algebra (median reach 1,056, n = 11, 6 over 1,000). Percent, rate and price word problems (median 112,
   n = 5, 0 over 1,000) go to carousels and Stories, not Reels. Mental-arithmetic tricks stay allowed (untested).
3. Grad school Reels: 25 to 32 s; the guess is on screen at frame 0 as 3 or 4 lettered answer tiles with the
   question ("Guess: A 5 years, B ..."), no intro line; then the 10 s timer, the reveal with the source, at most one
   extra fact, the follow card. Avg watch was 5.5 s (n = 4) vs 13.3 s for number-type Quant Reels.

**Experiment Reel (r3, 18:00; owner, 10 Dec: "add a trial reel posted each day with which you will experiment"):**
Meta refused trial_params on all 4 trial Reels (7 to 10 Dec; the account is not eligible yet), so the 18:00 Reel is a
normal Reel that tests ONE variable a day against the day's 12:30 Reel (r1, the control: same standard, same topic
type where possible). Queue it with `schedule.py ... --experiment` (no grid position). Before building, add a row to
`docs/daily/experiments.md`: date, id, the variable, the control's value, the test's value, the hypothesis, the
metric that decides it (reach, avg watch time, follows, saves/shares). Rotate variables; one at a time:
- hook type: question-first vs bold claim ("Nobody solves this in 10 s") vs "Most GMAT takers waste 2 minutes here"
  (only claims we can stand behind) vs a visual-first opening;
- length: 20 to 25 s vs 35 to 40 s;  - solving timer shown vs answer-first (trick shown, then the question);
- topic type: GMAT trick vs grad school fact vs meme vs "test day" relatable;
- first frame / cover: big number vs face-free drawn scene vs text-only;  - music on vs off;
- caption: one line vs long explanation; hashtags 0 vs 3 vs 5;  - on-screen text size and subtitle style.
The Monday weekly review fills in the result column (numbers at 48 h or more, n, and whether it is a real
difference), keeps a running "what works" list at the top of experiments.md, and moves winners into this file.
Trial Reels (trial_params) are tried again only when the weekly review sees the account become eligible.

**Retention (owner, 4 Dec; average watch was 11 s of ~45 s):** Reels target 25 to 40 s.
- Frame 0 to 2 s: the question AND a promise ("There's a 5-second trick." / "Most people do this the slow way.").
- Choices and the 10 s timer, then the ANSWER straight away, then the trick in 2 or 3 quick beats, then the follow
  card. The long trap and recap beats are cut: the trap is one line at most.
- A new visual event at least every 1.5 s.

**Grad school posts** (MBA and master's admissions, applications, deadlines, schools, careers, surprising facts):
every fact must be true and current, looked up the same day on a primary source (the school's own class profile or
admissions page, GMAC reports, official statistics), named in the caption ("Source: <school or body>, <year>") and
linked with the date checked in the rights note. No invented or rounded-up numbers, no rankings without the ranking's
name and year, no admissions promises, no school logos (names used descriptively only). If a fact can't be verified
today, pick another fact. Grad school Reels: voiced, v2 visuals, a "guess first" moment (e.g. "Guess the average
GMAT at this school" with 10 s on a timer) before the reveal, then the follow card.

**Memes**: relatable GMAT and application humour in ORIGINAL formats we draw ourselves: text panels ("Nobody: /
GMAT Data Sufficiency:"), expectation vs reality split panels, chat bubbles, "POV:" scenes with our own simple shapes,
tier lists, timers. Never a copyrighted meme image, movie/TV still, real person's photo, celebrity, brand logo or
recognisable character. Never punch down (no jokes about nationalities, gender, money or anyone's score). A meme
carousel is 2 to 4 slides: the meme, then a real, useful takeaway slide. A meme Reel ends with the takeaway and the
follow card. Captions still pass the lint.

## 1. Plan tomorrow (US Eastern)
| ET | Format | Rule |
|---|---|---|
| 07:30 | Story | top: yesterday's Story answer (`answer` field of the last Story) + 1-line reason; middle: a 5-second question |
| 08:00 | Carousel | Quant PS or Data Insights (DS, table, graph, two-part) |
| 12:30 | Reel (voiced) | one punchy Quant or DI insight: 60-Second Challenge, Trap Answer or Shortcut |
| 18:00 | Carousel | Verbal (Critical Reasoning or a short RC passage) on most days; strategy once a week |
| 21:00 | Reel (voiced) | a different section from the 12:30 Reel |
Weekly mix about 60% Quant + DI, 30% Verbal, 10% strategy. Nothing that repeats `docs/daily/topics.md` in 90 days.
Only exam content listed in `docs/exam-facts.md` (no geometry, no Sentence Correction; DS sits in Data Insights).
Grid: feed posts take the next positions from `docs/plans/<yyyy-mm>.md`, ground = (forest, paper, mint)[(pos-1) % 3],
publish order 08:00 carousel, 12:30 reel, 18:00 carousel, 21:00 reel. Update the next position in the plan file.

## 2. Write (originality and accuracy are the whole asset)
- Every question is written from scratch. Never copy, paraphrase or adapt GMAC, Manhattan Prep, TTP, GMAT Club or any
  book or course.
- Quant/DI: `build/items/<id>.py` with the hand solution in the docstring and an independent brute-force `compute`
  (PS) or `worlds/s1/s2/target` (DS). `python3 build/verify_math.py build/items/<id>.py` must PASS; every wrong
  choice must be wrong; DS statements must not contradict each other.
- Verbal: in the post script docstring, why the answer is right and one line on why each wrong choice fails. If two
  choices are defensible, rewrite.
- Difficulty is "our estimate". Never invent a statistic, percentile, score outcome, school average, testimonial or
  "most people pick X". Say "the trap answer is X".

## 3. Build
- Carousels: **v2 standard (owner, 28 Nov: "more graphics and more engaging")**. Reference:
  `build/posts/sample-v2-carousel.py`. Use `parts.cover_v2`, `question_v2`, `trap_v2`, `visual_step`, `answer_v2`,
  `recap_v2`, `cta_v2` and put a graphic from `build/graphics.py` on EVERY slide after the cover: people grids for
  counts, bars for comparisons, number lines for ranges/remainders/averages, Venn for overlaps, tables for Data
  Insights, donuts for parts of a whole, balance for weighted averages, steps for a method, vs panels for the trap.
  Cover: hook of 6 words or fewer plus a graphic teaser and the swipe hint. Question slide: choices as tiles and the
  "Comment your letter" chip. Max ~20 words of text per slide. Grad school carousels: big_number / bars / table of
  the sourced facts with the source on the slide. Memes: our own drawn panels, then a takeaway slide with a graphic.
  Older parts (cover, solve, ...) remain for reference only.
- Carousels (v1 notes): `build/posts/<id>.py` using `brand.Deck` and `parts` (cover hook 6 words or fewer; stake; question;
  3 to 5 solve slides, one idea each; answer with the filled bubble; trap; recap; CTA). Run it: `check: PASS`.
  Open a contact sheet and look at it. Fix anything ugly or crowded.
- Reels: **v2 standard (owner, 26 Nov: "more animation", "more time to read and solve"; 28 Nov: 10 seconds, "a follow invite at the end")**.
  Reference script: `build/posts/sample-v2-weighted.py`. For every GMAT question Reel:
  1. hook: the question as a picture, on screen at frame 0;  2. "Pick one" with the choices;
  3. **solving time: `Beat("You have ten seconds. Go.", reelkit.think_scene(question_html, 10, note="Answer right after the timer. New question daily: @805scorelab."), think=10)`** with
     the full question and choices on screen while the timer counts down (owner, 28 Nov: 10 seconds, not 20;
     also 10 s for Verbal). The note is the early follow line (VP, 2 Dec, test): GMAT-question Reels only; grad school
     Reels keep note="Lock in your guess."; the end follow card (step 8) stays; captions keep one ask;
  4. the trap, crossed out;  5. the solve as moving diagrams (counters, bars, number lines, icons that pop),
     a new visual event at least every 2 seconds;  6. the answer with the filled bubble;  7. the shortcut;
  8. **`reelkit.follow_card(letter)` with the line "Follow for a new question every day."**
  The engine adds kinetic word-by-word subtitles (numbers shown as digits), an ambient moving background and
  ticks in the last 5 s of solving time. Scenes must fit the smaller zone (top 150 to 1310 px) above the subtitles.
  Narrator (owner, 5 Dec: back to the original voice): Kokoro v1.0 `af_heart` (sherpa speaker id 3), speed 0.9,
  US English, no extra EQ (build/voice.py). EMMA (bf_emma) is retired. Rights notes say "synthetic voice Kokoro v1.0
  af_heart (Apache 2.0)". Target 35 to 60 s (gate 20 to 90 s). The old 3-second COUNTDOWN is retired. Narrator pitfalls: "what's"/"that's"
  are expanded automatically; a plural noun right after a number ("twenty students") gets dropped, so rephrase
  ("a class of twenty"); a bare letter at the end of a line gets dropped ("So it is answer C." passes).
- Reels: `build/posts/<id>.py` using `reel.Beat` / `reel.build`, **voiced** (owner, 21 Nov: voiceover on every Reel).
  Spoken lines write every number in words ("twenty percent", "one hundred dollars"); on-screen text uses digits.
  Hook = the question, on screen at frame 0. Every beat has a picture that acts the idea out. 25 to 45 s. Score v1
  only (`build/score.py`, sampled instruments); never the retired v0. Gates in reel.build must pass (word check,
  -16 LUFS, true peak <= -1.5, no static run > 2.5 s). Look at `contact.jpg`. Cover on the grid ground.
- Story: `story.make_story(...)`.
- Captions: `build/captions/<id>.clean.txt`, then `python3 build/caption_lint.py` must PASS. Line 1 is the hook within
  125 characters; 2 or 3 search phrases as normal sentences; one ask; max 5 hashtags; the line
  "Independent. Not affiliated with GMAC."; Reels add "Original audio by 805 Score Lab." and
  "Narration: AI-generated voice; script is our original work." No em dashes, links, bait or guarantees.
- Rights note `docs/rights/posts/<id>.md` (who made each element; music class ORIGINAL_GENERATED).

## 4. Queue and verify
1. `cd build && python3 schedule.py <id> <type> "YYYY-MM-DD HH:MM" --series ... --ground ... --pos N` for each post
   (stories: `--answer <letter>`). Reels go to their `media/<id>` branch automatically.
2. `python3 build/check_manifest.py` must print `manifest OK`. `IG_ACCESS_TOKEN=x python3 -I publish.py` must print
   `Nothing due.` (or only posts that are genuinely due).
3. Append the 5 rows to `docs/daily/topics.md`, one row per Reel to `docs/daily/quality-log.md` (measures + one next
   improvement; first fix the previous row's improvement), and commit with the session attribution lines. Push.
4. Dispatch `selftest` (`gh api -X POST repos/805scorelab/gmat-autopost/actions/workflows/publish.yml/dispatches
   -f ref=main -f 'inputs[mode]=selftest'`) and read the log: PASS. For a new Reel style, also `reel-selftest`.

## 5. Report
One short message: what is queued (5 posts, times), anything that failed and how it was handled, anything only the
owner can do. No recap of steps.
