# gmat-autopost: working rules

Content and publishing for the faceless Instagram page @805scorelab: since 22 Dec 2026 a fully autonomous premium
mathematical entertainment channel plus daily GMAT / master's application Stories and carousels (owner's
constitution V1.0, docs/studio/constitution.md). Independent, not affiliated
with GMAC. Ported from the sister page pietrocappellaro31-art/ib-autopost; nothing of its brand, music or content is reused.

- `docs/decisions-log.md` outranks everything else. Read it first every session.
- Fully autonomous (owner, 22 Dec 2026): no owner approval for any post. Videos must pass build/studio/gate.py
  (independent review >= 80/100, aim 90+; facts recomputed, encoded file measured) and are queued only by build/studio/reserve.py.
  Owner, 23 Dec: floor 80, always aim for 90 or more; below 80 an empty slot stays empty.
- Email pietrocappellaro31@gmail.com ONLY in an emergency (docs/studio/constitution.md, "Emergencies"); no reports.
- The 08:00 carousel sells our own products (owner, 31 Dec 2026): 4 product and 3 university carousels a week. `python3 build/products.py plan
  <date>` says which; `schedule.py` refuses anything else. Rules: docs/daily/daily-run.md, section 0.4.
- `publish.py` runs on GitHub Actions; `posts.json` is the manifest. A post with a `published_id` is never touched again.
- The publisher holds any Reel without a passed approval in docs/studio/approvals/. The v3 quiz Reel engine
  (build/reel3.py) is retired for publication; queued v3 Reels are marked `held` and never posted.
- Covers (owner, 31 Dec 2026: "better, cleaner covers"): films only through `build/studio/film_cover.py`, carousels only
  through `parts.cover_v3`. One short title, one picture, nothing else.
- Reels carry a track from Instagram's library (trending_audio.py, docs/music.md); a music problem never stops a Reel.
- The token never enters a conversation, a file or a log. Never queue anything while `posts.json` records `api_block`.
- Never commit MP4s or WAVs to main: a queued Reel's video lives on a temporary `media/<id>` branch, deleted once posted.
- Every question is original. Every Quant/DI answer is verified in code (`build/verify_math.py`). Never invent a number,
  statistic, percentile, credential or outcome. No em dashes anywhere. JPEG only. Render tall, then crop. Check the
  handle on every render. Manifest times are UTC, converted per date.
- `git pull --rebase` before pushing; never force-push (the workflow commits to main too).
