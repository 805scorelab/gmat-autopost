# Studio production log

| date (ET) | production | concept | result | notes |
|---|---|---|---|---|
| 2026-12-22 | studio-v104-penny | penny doubling vs $1M | approved (owner), queued 18:00 ET | benchmark |
| 2026-12-22 | studio-gears-v1 | coin rotation paradox, watch gears (pillar B) | rejected after 2 correction cycles (independent reviews 87 / 85 / 87, regression_vs_v103 each time) | facts, audio (-14.0 LUFS, -1.7 dBTP), render QC and safe areas all passed; gaps: 22.6 s vs 18.35 s, frame density, post-reveal holds. Nothing queued; reserve 0 |

Run 23 Dec 00:18 UTC (studio task): health OK (sl-penny-v104 published 23:01 UTC as 18151282078604948, last 10 workflow runs green, no api_block, no email). 23 Dec Story and carousel already queued. Film studio-gears-v1 rejected as above. Lessons for the next film: plan for 18-19 s from the start (one reveal, one second representation, no hold over 0.8 s), keep the subject filling the y 400-1400 band in every section, and give the background a role (V10.3's field carried meaning).
