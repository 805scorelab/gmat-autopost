# 805 Score Lab operating configuration (owner's constitution V1.0, 22 Dec 2026)

Durable form of the owner's Permanent Creative Constitution V1.0 and his instructions of 22 Dec 2026 ("no need for my
approval anymore, all autonomous"; "an email only in case of emergency"). Overrides earlier studio and Reel rules
where they conflict.

## Settings
- Mode: fully autonomous. No owner approval of topics, scripts, videos, captions or schedules.
- Videos: 3 original films a day in the slots 12:30, 18:00, 21:00 ET, one concept per film, one final MP4 per concept.
- Score (owner, 23 Dec 2026): publish at 80/100 or more from the independent reviewer; always aim for 90+ (a blind
  reviewer scored V10.3 itself 90). "Regression vs V10.3" is recorded but no longer a hard failure.
- Benchmark: The Penny That Doubles V10.3 (published as sl-penny-v104, the platform-safe layout). Code
  build/studio/penny_v103.py / penny_v104.py, notes docs/studio/benchmark-penny.md. It is the reference to aim at.
- Priority: 1 factual integrity, 2 quality (floor 80, aim 90+), 3 three a day, 4 speed. An empty slot stays empty.
- Reserve target: 6 to 9 approved, unpublished films.
- Every day also: 1 premium static Story (07:30 ET, build/studio/story_studio.py) and 1 carousel (08:00 ET), on
  GMAT Focus and master's applications (docs/daily/daily-run.md). Since 1 Jan 2027 the carousel follows the product and
  university week (daily-run.md section 0.4; owner, 31 Dec 2026).
- No new costs, no paid services, no ads, no engagement manipulation. The token never enters a conversation.

## Where each part lives
| Part | Implementation |
|---|---|
| Production | scheduled task "805 Score Lab Studio" (3 runs a day; each run makes one film, keeps Story/carousel covered, checks health) |
| Topic engine + content database | docs/studio/catalog.json (status per film, hook, mechanism, environment, pillar, performance); pillars A-F rotate; no repeat of concept, hook or mechanism |
| Research + math verification | docs/studio/verification/<production>.md: "## Computed checks" (python, two independent methods, exact arithmetic, simulation for probability) and "## Sources" (primary or official pages) |
| Animation + render | build/studio/kit (gfx, motion, typo, sound, globe, engrave, rigid, production) and the techniques in benchmark-penny.md |
| Independent QC | a separate reviewer agent (Agent tool, fresh context, never the producer) inspects the encoded MP4 (12+ frames incl. every transition, threshold, CTA) and writes docs/studio/reviews/<production>.json: the 11-part rubric (gate.py RUBRIC), all 16 hard-failure answers, a written comparison with V10.3, reviewer and producer session ids |
| Gate | build/studio/gate.py <production> <post-id> --review <json>: measures the file (spec, decode, black frames, loudness), reruns the verification code, validates the review (>= 80, aim 90; no hard failure), checks originality, writes docs/studio/approvals/<post-id>.json |
| Cover | **clean cover standard (owner, 31 Dec 2026)**: made only with `build/studio/film_cover.py` make() (one title of 2 to 6 words, one object, flat forest/navy/black ground, handle; no plates, subtitles or film text), saved as build/out/<post-id>/<post-id>-cover.jpg after the gate; schedule.py refuses any other cover. Examples: ladder_cover.py, benford_cover.py. Look at it at 300 px wide before queuing. Uploaded with the Reel (Instagram takes the cover only at upload) |
| Safe areas | every essential line inside y 250-1580 and x 65-960 (Instagram top bar, caption block, action rail) |
| Caption | build/captions/<post-id>.clean.txt, caption_lint PASS; line 1 = hook with the main search phrase; 3-5 specific hashtags (Instagram caps at 5) |
| Scheduling + reserve | build/studio/reserve.py fill / status |
| Publisher | publish.py on GitHub Actions: holds any Reel without a passed approval; caps 3 Reels, 1 Story, 2 carousels per ET day; duplicate guard; at most 3 attempts; api_block probe |
| Publication verification | published_id written back by the workflow; reserve.py marks "publication confirmed"; uncertain outcomes are reconciled against the account before any retry |
| Analytics | workflow insights mode -> docs/daily/performance.json; films reviewed at 24 h, 72 h, 7 d; lessons into catalog and benchmark-penny.md |
| Correction | at most 2 correction cycles per film (3 weakest points, rerender, fresh independent review); then simplify, replace or reject the concept; log in docs/studio/production-log.md |

## Emergencies (the only reason to email the owner)
Send one email to pietrocappellaro31@gmail.com, subject "[805 Score Lab] Action needed: <issue>", only when:
1. the Instagram token is expired or invalid, or posts.json records api_block, or a permission is missing;
2. the publisher workflow has failed in 2 or more consecutive scheduled runs, or a due post failed 3 attempts;
3. nothing has been published for 48 hours although the plan required posts;
4. 3 films in a row fail the gate after correction, or the reserve has been empty with unfilled video slots for 48 h;
5. a cost, a legal or compliance question, or an account or security change only the owner can decide.
Never for routine success, daily summaries or ordinary fixable problems. Log each email in docs/studio/alerts.md and
send at most one email per issue per 24 hours. Write what happened, what was already tried, and the one thing he must do.
