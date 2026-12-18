# Studio sample 01: "Lose 50%, gain 50%" (protocol v5.0, 18 Dec 2026)

A sample made to the owner's "Million-View Content Studio" protocol. Not queued: the publisher posts only v3 Reels
(owner, 13 to 14 Dec). Code: build/studio/percent_sample.py. Video, cover and style frames were sent to the owner.

## Brand DNA (provisional, from the channel's own evidence)
- What it is: original GMAT practice and the reasoning behind it, from an independent page (not affiliated with GMAC).
- Why follow: one idea a day you can use on test day, explained in under 30 s, with every number checked.
- Different because: we show the logic as a physical, visible thing instead of reading a solution aloud.
- Intended feeling: "oh, that's why" (a small, satisfying click of understanding), never panic about the exam.
- Voice: calm, plain, specific; numbers in words; no hype phrases.
- Visual personality: paper and ink. Grounds paper #F6F8F4, forest #013923, mint #BFFBD1; ink #06142B; one warning
  colour (#E5484D) only for the trap. Montserrat 800/900 for hero numbers, Inter for captions. Objects, not cards.
- Sound: af_heart narration, a quiet composed bed under it (-12 dB, ducked), tactile effects (snip, thock, click).
- Evidence used (performance.json, 17 Dec): 51 followers; Reels reach about 100 to 170 accounts; average watch about
  7 to 8 s on 25 to 45 s Reels; **0 shares on every post**; best Reel (13 Dec r1, digit counting) reached 1,062.
  Main gap: nothing gives a viewer a reason to send a video to someone.

## Gate 1: concept (5 angles)
1. Percent trap: -50% then +50% is not even (everyone with a bank account or a stock app gets it; shareable to
   anyone who invests). **Chosen.**
2. The digit-sum counting trick (our best performer) retold: proven, but repeats a recent topic.
3. Weighted average (prototype topic): already used.
4. "You can change only 3 answers": useful, but GMAT-only, narrow.
5. Grad school class-profile facts: credible but low surprise.
Share line: "A viewer will send this to a friend who invests or thinks percentages add up, because it explains in
25 s why a 50% loss needs a 100% gain."

## Gate 2: three visual directions
A. Paper ledger: one physical value bar that is cut, falls, grows and is copied. **Chosen** (the logic is the motion).
B. Kinetic typography only: strong type, but the idea becomes words again.
C. Stock-chart footage look: risks looking like generic finance content and needs real market footage we do not own.

## Gate 3: hooks considered
1. "-50%, then +50% = ?" over a full $100 bar (chosen; the object is on screen at frame 0).
2. "Your money is down 25% and you never lost 25%."
3. "This is why a 50% loss needs a 100% gain."
4. "The GMAT's favourite percent trap."
5. "Which is bigger: half of 100 or half of 50?"

## Attention timeline (as rendered, 26.4 s)
| Time | See | Hear | Reward / open question |
|---|---|---|---|
| 0.0 | $100 bar, "-50%, then +50% = ?" | "Your stock falls fifty percent" | question posed at frame 0 |
| 1.1 | cut line, top half falls away, $50 | snip, falling swell | first event inside 1.2 s |
| 3.0 | mint grows to $75 | "Then it climbs fifty percent" | are we back? |
| 4.5 | dashed ghost of $100, "Back to $100?" | "Are you back where you started?" | tension |
| 6.0 | red hatched missing quarter, "-$25", push-in | "No. You have seventy five dollars." | surprise |
| 8.5 | two blocks: -$50 (half of 100) vs +$25 (half of 50) | the reason | why it happens |
| 13.5 | forest ground; a copy of the $50 lifts and lands on top; "+100%" | "you need to gain one hundred percent" | signature moment |
| 18.0 | mint ground; "-50% + 50%" struck through; "x" | "Never add percent changes. Multiply them." | the rule |
| 22.0 | 0.5 x 1.5 = 0.75 builds line by line | "Half, times one and a half, is three quarters." | the tool to reuse |
| 25.0 | back to the bar, 805 Score Lab, @805scorelab | "Follow for more." | 1.4 s brand ending, loops to the opening |

## Scores (self-assessed from the render; no audience or outside-viewer data yet)
Viral creative quality: concept 14/20, opening 10/15, retention 13/20, payoff 8/10, shareability 10/15 (a
hypothesis until shares are measured), visual originality 6/10, sound 3/5, technical 5/5 = **69/100**.
Professional production: art direction 10/15, composition 9/15, motion 9/15, transitions 6/10, typography 8/10,
colour 7/10, sound 6/10, authenticity 7/10, finishing 5/5 = **67/100**.

## QA (checked on the encoded file)
- QC: -14.2 LUFS, true peak -2.0 dBTP, longest narration gap 0.6 s, captions inside the safe area, words shown =
  words heard, 1080x1920 30 fps H.264, AAC 48 kHz stereo. Facts verified in code (asserts in the script).
- Weak points, by timestamp, with the fix:
  - 0.0 to 6.0: flat 2D blocks on paper; add a real paper texture and a slight camera tilt so the bar feels like an
    object (major).
  - 13.5: the copy's arc is good but too quick to read as "the same $50 again"; hold 0.3 s at the top before it lands.
  - 18.0 to 22.0: the strike-through and "x" read like a slide; turn "+" physically into "x" (typographic morph).
  - Captions sometimes break mid-thought ("you need to gain 100% just to"); cut phrases at meaning, not word count.
  - Lower third (below 1440 px) is empty by design (Instagram's UI covers it).
  - Narration is synthetic af_heart; acceptable, but the protocol's "sounds human" bar is not fully met.
- Not done (not possible here): a research library of million-view videos (we cannot inspect Instagram videos from
  this machine), outside-viewer testing, and A/B/C versions.
