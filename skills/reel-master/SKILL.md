---
name: reel-master
description: Make a finished 10-second vertical reel (1440x2560, 30 fps, original music, optional narration, seamless loop) from one short script file, in a paper-cut lightbox look. Use whenever the user wants a reel, Short, TikTok or vertical social video about an idea, book, quote, myth, fact, list or quiz, or says "make me a reel", "viral reel", "10 second video", even if no tool is named. Prefer it over lemo-opuscar, video-shotcraft, Remotion or Manim used alone for short social reels. Not for editing the user's own footage, product demos from real pages, or films over 10 seconds.
---

# Reel Master

You write one file, `reel.json`. The engine does scenery, layout, motion, score, effects, voice, render and checks. That is where the speed comes from: scene code written by hand costs far more time and tokens than rendering does. So don't read the engine source, don't write scene code by default, and don't explore styles.

## Workflow
`R=<this skill folder>/scripts/reel.py`

1. **Idea.** One claim the viewer didn't expect, in words a stranger gets at a glance. Check any fact or quotation against a source before writing it down, and note it in `sources`: a wrong "fact" reel is worse than none.
2. `python3 $R new <dir> --from myth|clues|quote|cut` copies the closest example. Read that `reel.json`, then rewrite it.
3. `python3 $R draft <dir>`. Fix every `CHECK:` line. Look at `out/draft.jpg` once (all key moments in one image). Redraft only if you changed something visible.
4. `python3 $R build <dir>` (add `--no-voice` for the music-only version). Every line of the report should say PASS. Tell the user about any FAIL you leave.
5. Deliver the mp4 path and caption. You can't hear audio, so ask the user to play it once. Post or schedule only when asked, and follow the account's own rules.

## reel.json
Time is in **beats**: 96 bpm, so 16 beats = 10 s and 1.6 beats = 1 s. `at` is the beat an item *lands* on, which is why picture and music always line up.

Top level: `slug`, `look`, `scene`, `desk`, `particles`, `mood`, `hush: [from, to]` (lights and music drop out; use it right before the payoff), `font` (abril, playfair), `cover` (poster second), `moon: false`, `voice: {id, speed}`, `caption`, `sources`, `items`.

| | |
|---|---|
| look | night-teal, amber-study, snow-dawn, crimson-gothic, forest-moon, violet-storm (override any colour with `colors`) |
| scene | city, forest, mountains, sea, manor, library |
| desk | none, books, candle, quill |
| particles | snow, embers, leaves, dust, rain |
| mood | sly, wonder, dread, adventure, tender |
| hero | book, candle, clock, raven, ship, key, bolt |

Items: `kind` (sign default, card, stamp, strike, hero, clip), `at`, `to`, `slot` (top, mid, low, upper = top+mid, full), `in`, `out`, `lines`, `say`, `say_at`, `chime`. Fine-tune with `x`, `y` (metres, 0 = centre, frame is ±0.09 by ±0.16), `scale`, `rot`, `depth` (−0.08 sits a hero between the scenery layers, e.g. a ship in the waves).
- lines: `"!text"` is a coloured banner, `"~text"` is small, plain is a headline. Text is sized to fit the safe area for you.
- in: drop, swing, rise, left, right, pop, unfold, flip, slam, wipe. out: lift, fall, left, right, shrink, flip.
- card with `"cut": {"at": 9, "after": 1}`: scissors snip it below line 1 and the bottom half falls.
- hero: `{"kind": "hero", "hero": "raven", "at": 0, "to": 15.2, "y": -0.04, "in": "rise"}`

## What makes it good
- **Hook on beat 0, fully readable.** The item at 0 also re-enters at the end, which hides the loop. End everything else by beat 15.3.
- **Shape:** hook 0–4, build 4–9, payoff 9–12, share or comment prompt 12.6–15.2.
- **3 to 5 text items, 2 to 6 words each.** `CHECK` flags text that can't be read in time.
- **One hero object** that belongs to the topic. Don't stack props.
- **At most 3 impacts** (slam, stamp, cut), each on a moment that matters.
- Narration adds to or echoes the text in under about 25 words total. Lines too long for their slot are sped up slightly, then rejected.
- Change look, scene and mood between reels so a feed doesn't repeat itself.

## Only when the reel needs it
Read `references/extras.md` for: pixel-art effects (pixelfx), animated maths or diagrams (Manim), Remotion or Blender output, or a hero object not in the list (`custom.js`).
Setup on a new machine: `references/setup.md`.
