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

## 0.4 The 08:00 carousel: products and universities (owner, 31 Dec 2026; from Fri 1 Jan 2027)
Owner: "sponsorize products in carousels posted 4 time weekly" and "carousels about universities posted 3 times weekly
with product sponsorized at the end"; products are the ones on our website. This replaces the carousel column in
section 0.5 and the carousel rows in section 1. Still one carousel a day. No meme carousels.
| Day | Carousel | Product | Content before the product |
|---|---|---|---|
| Mon | product | The Whole Test | a Quant or Data Insights question |
| Tue | **university** | The Whole Test | one school or program |
| Wed | product | The Short Way | a question with a long way and a short way |
| Thu | **university** | Online mock tests | one school or program |
| Fri | product | Online mock tests | a Verbal question |
| Sat | **university** | All three books | one school, or a comparison of a few |
| Sun | product | Guess First | a surprising puzzle, answer verified in code |
1. `python3 build/products.py plan <date>` prints the day's kind and product. `python3 build/products.py check` compares
   every price, fact and buy link with the files the website is published from. If it fails, correct
   build/products.json from the website first (and any queued, unpublished carousel that shows the old value).
2. **Product carousel, 8 to 10 slides:** cover, question, trap, one or two visual steps, answer, recap, then
   `products.inside(id)`, `products.what(id)`, `products.offer(id)`. The question must be worth saving without the
   product. No `cta_v2`: the offer is the last slide. Reference: build/posts/2027-01-01-c1.py.
3. **University carousel, 7 to 9 slides:** cover, guess-first question, answer, three or four slides of sourced facts,
   recap, then `products.offer(id, "<headline that links the school to the product>")`. The grad school rules in 0.5
   hold: facts read the same day on the school's own page, source on the slides and in the caption, no logo, no school
   photo, no ranking without its name and year. Do not repeat a school with the same fact within 90 days. Vary: test
   policy, scores, tuition, deadlines, length, class; MBA and master's; Europe, UK, US, Asia. The website's list
   (`src/schools.mjs` in 805scorelab/805scorelab.github.io) gives ideas and links; read each number again on the
   school's page. Never suggest that a school approves us or the product. Reference: build/posts/2027-01-02-c1.py.
4. **Selling honestly:** only prices and facts in build/products.json. No score promise, admission promise, fake
   discount, countdown, invented review or "bestseller". Show only the product pages in build/products/ (already public
   on the website). Never post a paid question, trick or puzzle that the website does not give away, and never say that
   a question we wrote for the post comes from a book.
5. **Caption:** as in section 3, plus one or two sentences with the product's name, the words "our own" (so that it is
   clear we are selling our own product) and the plain address 805scorelab.github.io/shop. A price is followed by
   "plus tax where due". No "link in bio".
6. Queue with `--promo product:<id>` or `--promo university:<id>`. schedule.py and check_manifest.py refuse a carousel
   that does not follow the plan. Write "product" or "university" and the product in its row in docs/daily/topics.md.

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
today, pick another fact. Grad school Reels: voiced, v3 visuals, a "guess first" moment (e.g. "Guess the average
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
| 07:30 | Story (every day, owner 22 Dec) | premium static Story (`build/studio/story_studio.py`): yesterday's answer + 1-line reason; a 5-second question on GMAT Focus (Quant, Verbal, DI) or on master's applications (rounds, test policy, essays, scores; facts verified the same day on the school's or GMAC's own page, named on the card); one original graphic that sets up the question without giving it away |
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
  `build/posts/sample-v2-carousel.py`. Use `parts.cover_v3`, `question_v2`, `trap_v2`, `visual_step`, `answer_v2`,
  `recap_v2`, `cta_v2` and put a graphic from `build/graphics.py` on EVERY slide after the cover: people grids for
  counts, bars for comparisons, number lines for ranges/remainders/averages, Venn for overlaps, tables for Data
  Insights, donuts for parts of a whole, balance for weighted averages, steps for a method, vs panels for the trap.
  Cover (**clean cover standard, owner 31 Dec 2026**): `parts.cover_v3(hook, visual)`: a hook of 2 to 6 words and ONE
  big picture, nothing else (no chip, difficulty, sticker or sentence); reference `build/posts/2027-01-01-c1.py`. The
  difficulty estimate goes on the question slide or in the caption. Question slide: choices as tiles and the
  "Comment your letter" chip. Max ~20 words of text per slide. Grad school carousels: big_number / bars / table of
  the sourced facts with the source on the slide. Memes: our own drawn panels, then a takeaway slide with a graphic.
  Older parts (cover, solve, ...) remain for reference only.
- Carousels (v1 notes): `build/posts/<id>.py` using `brand.Deck` and `parts` (cover hook 6 words or fewer; stake; question;
  3 to 5 solve slides, one idea each; answer with the filled bubble; trap; recap; CTA). Run it: `check: PASS`.
  Open a contact sheet and look at it. Fix anything ugly or crowded.
- Reels: **v3 standard (owner, 13 Dec 2026: "Make this the standard from all the videos posted from now on").**
  Engine `build/reel3.py` (config `build/brand.json`: colours by role, fonts, narrator lock, render_version).
  Reference scripts: `build/posts/2026-12-14-r1.py` (GMAT question), `2026-12-14-r2.py` (grad school),
  `2026-12-16-r2.py` (meme), `prototype-v3.py` (every scene type). A script is a list of
  `Beat(say=..., show=..., scene=(kind, data), think=0)` ending in `main(ID, beats, series=..., ground=..., cover_title=...)`.
  - `say` is what the narrator reads (numbers in words); `show` is the same words on screen (digits, `*stars*` mark
    1 to 3 emphasis words per beat). On-screen words must equal spoken words (QC checks it). "Follow for more." is
    added to the last beat automatically: do not write another follow line.
  - Scene kinds: `chat` (names, messages [("them"|"me", text)]: typing dots, pops), `list` (title, items: roll list),
    `arrows` (mode, lanes [(left, right, "right"|"left"|"both")]), `circles` (left/right = (label, value, radius),
    gap; consecutive circles scenes morph the gap), `countdown` (seconds=10, delay, question [lines], choices),
    `equation` (lines, at [seconds]; last line in mint, auto-fit), `lock` (answer, label, letters="ABCDE": the
    805 signature). Keep scene text short: the stage is 820 x 730 px.
  - GMAT question Reel order: hook (the question as a picture + a promise, on screen at frame 0) -> `countdown`
    with "You have ten seconds. Go." and think=10 (question and choices on screen; owner 28 Nov: 10 s) -> `lock`
    with "The answer is C, four hundred." (answer right after the timer, owner 4 Dec) -> the trick in 1 to 3 beats
    (`equation`, `circles`, `list`, `arrows`) -> the trap acted out as a `chat` -> outro (automatic).
    Grad school: hook -> countdown with lettered guesses -> lock (letters="ABCD" for 4 guesses) -> the extra fact ->
    a `list` naming the source. Memes: `chat` first, then `circles`/`list` for the takeaway.
  - Target 25 to 45 s. Use a different scene kind for neighbouring beats where you can; never two beats of plain text.
  - QC must pass or `main` exits 1 and schedule.py refuses the Reel: -14 LUFS (-15 to -13), true peak <= -1 dBTP,
    narration silence <= 1.2 s (countdown and outro exempt), captions in the safe zone, words heard = words shown,
    .srt <= 6 words per cue, 1080x1920 30 fps H.264 + AAC 48 kHz, narrator = brand.json, music seed differs from the
    last Reel. Then look at 6 to 10 stills (hook, each scene, outro) and the cover; fix anything clipped or crowded.
  - Experiment variables available in v3: `lead_in=1.5` (scene first, words after 1.5 s), `music=False`, beat order
    (answer-first, trick-first), length, hook wording, cover title, scene kind. One variable per r3.
    Also (17 Dec): equation `big` (last-line size, default 118) and `cover_px` in main (cover title size, default
    120) for big-number first frames and covers.
    Also (19 Dec): `caption_px` (body caption size, default 84) and `caption_words` (words per caption phrase,
    default 7) in main for subtitle-style tests; chat `t0` (negative = hook bubble on screen at frame 0).
  - Narrator (owner, 5 and 10 Dec): Kokoro v1.0 `af_heart`, speed 0.9, no extra EQ, locked in brand.json. Rights
    notes say "synthetic voice Kokoro v1.0 af_heart (Apache 2.0)"; music class ORIGINAL_GENERATED (score v1 bed, the
    licensed library is unreachable from the build machine); sound effects synthesized in build/sfx3.py.
    Narrator pitfalls: a plural noun right after a number can get dropped ("a class of twenty" is safer); a bare
    letter at the end of a line can get dropped. If the word check fails, rephrase with plainer words.
  - Covers: series name and episode number (stable per Reel in docs/daily/series-episodes.json), `cover_title` of
    6 words or fewer, grid ground from `ground=`; answer bubbles only on quiz Reels.
  - Re-render: bumping `render_version` in brand.json makes `python3 build/rerender.py` rebuild every queued,
    unpublished v3 Reel (same id, slot, position). The daily Reels task runs it.
  - The v2 engine (`reel.py`, `reelkit.py`, `sample-v2-weighted.py`) is retired for new Reels; kept for reference.
- Story (owner, 22 Dec 2026: daily, static, same quality level as the films): `build/studio/story_studio.make_story`
  with a graphic callable (e.g. `coin_grid`, or a new one drawn in the same palette). Navy security paper, emerald
  guilloche, copper and gold; nothing essential above y 250 or below y 1640. The old `story.make_story` black card is
  retired. Look at the JPEG at full size before queuing.
- Captions: `build/captions/<id>.clean.txt`, then `python3 build/caption_lint.py` must PASS. Line 1 is the hook within
  125 characters and carries the main search phrase people actually type (Instagram search matches caption words;
  hashtags are capped at 5 per post since Dec 2025). Then 2 or 3 search phrases as normal sentences, the key numbers,
  the assumptions; one ask tied to the discovery (send/save); 3 to 5 hashtags, specific topic tags first (e.g.
  #exponentialgrowth, #GMATquant, #MBAapplication), never generic reach tags; the line
  "Independent. Not affiliated with GMAC."; Reels add "Original audio by 805 Score Lab." and
  "Narration: AI-generated voice; script is our original work." No em dashes, links, bait or guarantees.
- Rights note `docs/rights/posts/<id>.md` (who made each element; music class ORIGINAL_GENERATED).

## 4. Queue and verify
1. `cd build && python3 schedule.py <id> <type> "YYYY-MM-DD HH:MM" --series ... --ground ... --pos N` for each post,
   carousels also with `--promo` (section 0.4)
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
