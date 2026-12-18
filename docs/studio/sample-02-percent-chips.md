# Studio sample 02: "Lose 50%, gain 50%" with a chip stack (V5.0 + V5.1 compliance report, 18 Dec 2026)

Selected cut: B, 17.2 s (build/studio/percent_v2.py B). Not queued: the publisher posts only v3 Reels (owner, 13 to
14 Dec). Sample 01 scored 69 (viral) and 67 (production), below the V5.1 bar of 90, so this is a substantive revision,
not a polish.

## What changed from sample 01, and why (V5.1 rule)
| Rule | Sample 01 problem | Sample 02 |
|---|---|---|
| 2 magnitude | plain rectangles | a stack of twenty $5 chips you can count; ten slide off and tumble, five drop back in; each chip carries the 805 mark |
| 3 ordering | "Back to $100?" asked after the bar already showed $75 | the full question is on screen at frame 0 ("-50%, then +50%. Back to even?"); the value reads "$?" until the narrator says "$75"; the spoken question was cut because the visuals answer it |
| 4 compression | one 26.4 s cut | cut A 24.5 s vs cut B 17.2 s (29.6% shorter); B chosen |
| 5 text | headlines overlapped (alpha bug), frame-0 headline faded in from nothing, captions split mid-thought | every frame's text boxes are checked for collisions in code (0 collision frames in the final render); frame 0 starts complete; captions cut at sentences and commas |
| 6 promotion | separate brand end screen | no end screen; the brand is on every chip and the handle sits under the final two stacks; "Follow for more." is 1.4 s of narration over content |
| 7 signature | evenly weighted scenes | one scene gets the strongest treatment: hard cut to forest, a dashed $100 line, ten chips drop in on an accelerating rhythm with rising clicks, the line flashes when full, "+100%" at 250 px, 6% push-in |

## Why B over A
A adds three lines: "You are not back to even" (repeats what the headline already says), "The drop took half of 100.
The climb only added half of 50." (clearer, but the two labelled piles already show it), and "Half, times one and a
half, is three quarters." (reads aloud an equation already on screen). B keeps every idea and loses 7.3 s of repetition.

## Opening timestamp analysis (B)
- 0.00 s: 20-chip stack labelled $100, headline "-50%, then +50%." and "Back to even?" (complete proposition).
- 0.71 s: first event; ten chips peel off the top and tumble out to the left, with a scatter of clicks.
- 2.2 s: five mint chips drop in one by one (one click each); the value shows "$?".
- 4.2 s: the answer, "$75", the red dashed gap and "-$25"; headline "Not even."

## Attention timeline (B)
| Time | See | Hear | Reward / open question |
|---|---|---|---|
| 0.0 | $100 stack, the question | "Your stock falls 50%." | question posed |
| 0.7 | ten chips tumble away, $50 | scatter of chip clicks | first event under 1 s |
| 2.2 | five chips drop in, "$?" | "Then it climbs 50%." | is it even? |
| 4.2 | $75, red gap, "-$25", "Not even." | "You have $75." | answer |
| 5.5 | the pile splits: 10 chips ($50, 50% of $100) vs 5 chips ($25, 50% of $50) | "The climb was half of a smaller pile." | why |
| 8.0 | forest; $50 of chips under a dashed $100 line | "After losing half," | tension |
| 9.5 | ten chips fall in, accelerating; line flashes; "+100%" | "you need to gain 100% just to get back." | signature |
| 12.2 | mint; "-50% + 50% = 0" struck in red | "On the GMAT, never add percent changes." | the rule |
| 14.8 | "x0.5 x1.5 = x0.75"; $100 and $75 stacks side by side | "Multiply them." | the tool to reuse |
| 15.8 | same frame, @805scorelab under the stacks | "Follow for more." | 1.4 s call to action |

## Shareability
"A viewer will send this to a friend who invests or who thinks percentages add up, because it shows in 17 s why a
50% loss needs a 100% gain." This is a hypothesis: the account has 0 shares on every post so far, so it is unproven.

## Typography inspection (rendered frames)
Checked frame by frame around every headline change (0.0, 4.0 to 4.6, 5.4 to 7.3, 7.9 to 8.1, 9.4 to 10.6, 12.2,
14.7 to 15.8, 17.15 s) and by the automatic collision check on all 516 frames: no overlapping headlines, no text over
text, no incomplete opening. Found and fixed during review: frame-0 headline missing; "$50" label covered by falling
chips (chips now leave to the left, label waits); a caption split "smaller / pile."; "= x0.75" colliding with the
"$100" stack label (caught by the checker); labels drawn over chips still in motion; a near-empty frame at 5.7 s
(replaced by a continuous move of the same chips).

## Technical verification (encoded file)
-14.3 LUFS integrated, true peak -2.0 dBTP, longest narration gap 0.55 s, captions inside the safe area, words shown =
words heard (Parakeet check), 1080x1920, 30 fps, H.264, AAC 48 kHz stereo, 2.2 MB. All numbers asserted in code
(20 x $5 = $100; 10 chips = $50; 50% of 10 chips = 5 chips; 15 chips = $75; 10 more chips = +100%; 0.5 x 1.5 = 0.75).

## Scores (evidence-based; my own review of the render, no audience or outside-viewer data)
Viral creative quality
| Category | Score | Evidence |
|---|---|---|
| Concept and relevance (20) | 15 | money framing reaches beyond GMAT students; the GMAT link arrives late (12.2 s) |
| Opening (15) | 11 | complete proposition at 0.0 s, first event at 0.71 s; frame 0 is a still stack plus text, not a surprising image |
| Retention (20) | 15 | 17.2 s, a visual event every 1 to 2 s; 12.2 to 17.2 s is typographic and slower |
| Payoff (10) | 8 | the +100% fill is a clear, satisfying reward |
| Shareability (15) | unassessed | no share data yet; hypothesis above |
| Visual originality (10) | 7 | branded chips are ours; the act 4 equation layout is ordinary |
| Sound and narration (5) | 3 | chip foley lands on every action; narration is clearly synthetic |
| Technical (5) | 5 | all checks pass |
| Total | 64 of 85 assessed | |

Professional production: art direction 11/15, composition 11/15, motion 10/15, transitions 7/10, typography 8/10,
colour, lighting and materials 7/10 (flat-lit 2D chips, no real material response), sound 6/10, authenticity 7/10
(synthetic voice), finishing 5/5 = **72/100**.

## Below 90: the limits, honestly
- Narration: af_heart is the best voice available here and still sounds synthetic. Recording a human voice for the
  narration (the owner or a hired voice) is the single biggest lift available.
- Materials and lighting: there is no 3D renderer on this machine (no Blender, no GPU) and installs are blocked, so the
  chips are drawn in 2D. Allowing installs (Blender) would allow real lit chips.
- Shareability and retention can only be scored from real data: post it (or an A/B pair) and read shares, average
  watch time and skip rate at 24 h, 72 h and 7 days.
- Outside-viewer testing (V5.0 section 37) was not possible here.
