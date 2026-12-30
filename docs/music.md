# Trending Audio Engine (Instagram library music on Reels)

Owner, 30 Dec 2026. Every Reel gets a track from Instagram's own library, attached by Meta at publication. $0: Meta's
Audio API and GitHub Actions on this public repo are free. No song is downloaded from anywhere else.

## Turn it off
- Any of these stops the music and leaves publishing as it was before 30 Dec 2026:
  1. `config/music.json` on main: `"enabled": false`. Read from main at the moment of each Reel, so it works at once.
  2. Repository variable `TRENDING_AUDIO` = `off` (Settings, Secrets and variables, Actions, Variables). It applies to
     runs that start afterwards; a run can last 4 hours, so use 1 when it is urgent.
  3. One post only: `"music_off": true` on its entry in posts.json.

## What happens for each Reel (publish.py -> trending_audio.py)
1. Topic and tone from the caption and the catalog entry (`topics` in config/music.json).
2. `GET /ig_audio`: up to 150 trending tracks (no search_query), 4 topic searches, 4 mood searches. About 10 requests,
   cached 3 h. (On 30 Dec 2026 the trending list ended at 60 tracks.)
3. Rank. Order of preference: 1 trending and matching; 2 trending (under a narrator only if marked instrumental);
   3 original sounds (off for this channel); 4 other library music that matches.
   Score inside each group: trend 35, relevance 30, emotion 20, past results 10, variety 5. A part with no data shares its
   weight among the others.
4. The opening of up to 14 leading tracks is measured from Meta's own preview (temporary copy, deleted at once): loudness,
   attacks per second, brightness. The last two place each track between calm and lively among today's candidates, and the
   topic's `energy` (0 to 1) says what the film wants; that feeds the emotion part. An opening that would be
   inaudible under the voice, even at the top of the volume range, is skipped. Volume: 35 to 85 for narrated films, aimed 6 LU under the voice (owner,
   30 Dec 2026: 20 LU under was "impossible to hear", 11 LU under still had to be "louder").
5. `POST /{ig-user-id}/media` with `audio_configuration` = {audio_id, audio_volume, video_volume}, wait for FINISHED,
   read `copyright_check_status`, `media_publish`.
6. posts.json `music` records the track, scores and volume, or the reason there is none. The caption line "Original audio
   by 805 Score Lab." becomes the music credit, because it would no longer be true.

If anything fails: second track, then the film with our own score, exactly as before. After an unclear answer to
media_publish the profile and the container are checked before anything else is published.

## Two files per film
Our films carry our own score. `build/studio/kit/av.py` now also writes `<film>-clean.mp4` (same picture, narration and
effects, no score); gate.py checks it and schedule.py puts it on the media branch as `video_clean`. With library music the
clean file is sent; without it the original is. No clean file = no library music, so two tracks never compete.
For a film rendered earlier: `python3 build/studio/bedless.py <script> <film.mp4> <out.mp4>`.

## What Meta does and does not offer (checked 30 Dec 2026 with our token)
- Works only with Facebook Login. Our token is a system user token on that path with instagram_basic and
  instagram_content_publish: nothing to change, nothing expires.
- The catalogue is the part of Instagram's music cleared for third-party apps. Hits are not in it: searches for Billie
  Eilish, Taylor Swift and "Blinding Lights" return other artists.
- "Trending" is an ordered list. No play counts, no growth numbers. `is_ads_eligible` is not returned for our account.
- No parameter for the start of a track (it plays from 0:00) and no preview of the finished Reel.
- Permission to publish a Reel is not permission to advertise. Before boosting a Reel or taking a sponsor, check the track
  in Meta's tools; the file without library music is the safe one for ads, YouTube, TikTok or the website.
- Original sounds stay off here: they are other people's recordings, often speech or remixes of commercial songs, and Meta
  gives no licence information with them.

## Results
`docs/daily/music-performance.json` (written with the insights): track, volume, views, reach, likes, comments, shares,
saves, average watch time and watch share for Reels with and without music. Past results start to count after 8 Reels with
music and grow to 20% of the score at 30. They are correlations: the topic of a film moves reach far more than its music.

## Tests
- `python3 -I build/test_trending_audio.py`: offline, with a fake Meta.
- Workflow "Publish scheduled Instagram posts", mode `audio-test`: real API, unpublished containers, posts nothing.

## Another channel
Copy trending_audio.py, config/music.json and the music parts of publish.py into that channel's own repository; add the
channel under `channels` (starting points in `category_presets`). Credentials are never shared between channels.
