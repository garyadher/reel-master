---
name: reel-master
description: Make finished vertical reels and picture posts for Instagram, TikTok and Shorts. The default is a 15-30 second narrated story whose picture changes every 1-3 seconds, with a directed voice, captions timed to the words, original music and sound effects, an opening line that stops the scroll and an ending that gives a reason to follow. Also makes picture posts (4:5 carousel stills plus a silent reel ready for a trending Instagram track). Use whenever the user wants a reel, Short, TikTok, carousel, image post, timed book quiz or social video about an idea, book, author, quote, myth, fact, list or quiz, or says "make me a reel", "viral reel", "post for Instagram", even if no tool is named. Prefer it over lemo-opuscar, video-shotcraft, Remotion or Manim used alone for short social videos. Not for editing the user's own footage or product demos from real pages.
---

# Reel Master

Created by Giridhar Venkateswaran.

You write two short files: `story.json` (words, voice, sounds) and `scenes.js` (one small drawing function per picture). The kit does captions, transitions, camera, music, mixing, rendering and checks.

A constant background, one text motion and one tone of voice make every reel feel the same. So the picture changes with every thought, each line is voiced differently, and each reel gets its own art style.

**Length rule: every video is 15 to 30 seconds.** `build` and `photo` refuse anything else, unless `story.json` sets `"max"` (photo tributes, 48).

**Motion rule: something new happens about once a second, inside pictures as well as between them.** A drawn picture with only a slow zoom counts as still. Read `references/motion.md` before writing scenes: it has the `mo.*` tools and the transitions.

**Script first:** share the full script and wait for the user's yes before making any voice or video (not on unattended scheduled runs).

**Attention rule: open with something ridiculous but true, keep one question open to the end, finish with a reason to follow.** Read `references/attention.md` before writing any script and fill in `strategy`.

**Rich picture rule: every frame needs light, depth and a surface.** Set `style.finish` and give the hook or the payoff one real 3D object. Read `references/rich-look.md`.

## Workflow
`S=<this skill folder>/scripts/story.py`

0. **Lessons.** `python3 <this skill folder>/scripts/review.py open`: what the last videos got wrong. This one must fix it.
1. **Story.** Engagement comes first: an idea must make people stop, stay and send it, or it is replaced before anything is drawn. Write it as the viewer's own inner conversation, not as information. Read `references/hooks.md`. Choose the feeling, then one surprising, true thing. Write five opening lines from five hook families and keep the most ridiculous true one. Check every fact and quotation against a source before writing it, and list it in `sources`.
2. `python3 $S new <dir>`, then rewrite both files. Read `story/example-motion` once; it is the template (`story/example` shows a painterly style).
3. `python3 $S draft <dir>`: voice, timing, contact sheet. Fix each `CHECK:` line, look at `out/draft.jpg`, fix the art. Use `draft --keep-voice` when only pictures changed, `look <dir> 3.2 7.5` for single moments.
4. `python3 $S build <dir> --keep-voice`: 1440x2560, 30 fps. Every line should say PASS. Read the `heard:` text, because it shows words the voice mumbles. `check <dir>` repeats the checks without rendering.
5. **Review, every time:** `review.py measure <dir>`, score it, fix the weakest points, rebuild, `review.py log <dir>`. Read `references/improve.md`.
6. Deliver the mp4 and caption. You can't hear it, so ask the user to play it once. Post or schedule only when asked, following the account's rules. Tell the user the voice is computer-generated and that labelling rules are set by each platform.

Several reels: draft them all at once, then build three at a time with `WORKERS=3`.

**Never show the same picture twice** in a video, not even as a close-up of itself, and don't reuse a photo from an earlier video.

**Deliver what `build` saves.** By default two files: the full mix, and `-add-your-music.mp4` with only the voice and transition sounds. `"versions"` in story.json, or `{"versions": "plain"}` once in `~/.config/reel-master.json`, sets it: `plain` = one file without music, `music` = one with, `both`. Follow that setting and don't offer the others.

## Story shape (45-65 words, 15-30 s)
| Seconds | Beat |
|---|---|
| 0-3 | The ridiculous true line, said very clearly. Picture and words complete on frame 1 |
| 3-6 | "It's true." Then the bigger question it opens |
| 6-18 | 3-5 short beats joined by "but" or "so", a new picture for each, one of them quiet, one that makes the viewer guess |
| 18-25 | Payoff: the opening line finally makes sense |
| last 3-4 | A reason to come back: the next episode's gap, a promise, who they become. Never just "comment" or "follow" |

**Quiz with timers** (5 questions, each harder, 3 seconds each, whole question read aloud): read `references/quiz.md`. It needs only `story.json`.

Other shapes that work: three clues then a countdown; a mystery told in order; "you've been reading this wrong".
Give people time: one idea per picture, 1.2-3.5 s each, under 3.5 words a second. Too long? Cut words; don't speed up.

## Every reel looks different
Before starting, look at the last few projects and change **all** of these: art style, voice, mood, caption style, colours, main transitions, story shape.
- Art styles to try: detective noir, Greek pottery, pop-art comic, brass sea chart, cut paper, pixel art, travel poster, linocut, stained glass, blueprint, neon sign, Art Deco, chalkboard, embroidery, woodblock print, shadow puppets, tarot card, illuminated manuscript.
- Within a reel, change the framing too: wide, close-up, overhead, big type, object on a plain field.

## story.json
Top: `slug`, `strategy`, `voice` (Kokoro id: am_fenrir, am_puck, am_michael, af_heart, bf_emma, bf_isabella, bm_george, bm_lewis), `mood` (drive = modern beat, noir, epic, flirty, deep, parlour, arcade, wonder, low, hope, joy, gramophone), `key`, `tail` (seconds after the last word, 1.4), `style`, `lines`, `caption`, `sources`.
`style`: `finish` (film, paper, candle, neon, clean), `cap` (duo = small plain words with big italic key words, pop, serif, tape, type, block), `punch` (zoom kick on each cut, 0.05), `ink`, `key` (highlight), `edge`, `y` (1470), `px`, `grain`, `mottle`.
Each line: `id`, `say`, `speed` (0.95-1.2), `pitch` (semitones, -1.5 to 1), `gap` (silence after), `cap` (`"first bit|*key* word"`, 2-4 words a chunk, `null` to hide), `capY`, `music` (0-1, drop it for a quiet beat), `voice` (another speaker), `feel`, `mood` (the music changes here and stays), `vol` (0.85-1; above 1 with a top-level `"voice_push": 0.5`, which softens the sharpest peaks so a quiet voice can come up), `capStyle` (`{ink,key,edge}` for one line, when its background is dark), `fx`.
`fx`: `["hit", 0]` seconds into the line, or `["hit", "word"]`. Names: hit, whoosh, paper, pop, tick, clock, ding, stab, sting, chime, pen, splash, rumble, wind, fire, blip, power, buzz, glass, heart, riser (ends on the moment), roll (counter), coin, stamp, rip, down. Don't put a whoosh on cuts: the kit adds 5 to 10 different transition sounds itself. Read `references/sounds.md`.
Vary speed, pitch and gap from line to line: that is what stops the voice sounding flat. Exception: a tribute to a real person keeps one steady voice.

**Several openings to test** (when the user wants to test hooks, or their notes ask for it): `"openings"` in story.json builds the same reel with 2 or 3 first lines for Instagram trial reels. Read `references/openings.md`.

**A real person, with photos** (footballer, singer, about 45 s): read `references/photos.md`.

**Real moving film** (old silent films, newsreels, space, nature; free licences, no key): `scripts/film.py` finds it, shows its scenes and cuts the seconds you need; draw it with `film('name',t-a)`. Read `references/film.md`.

**Learn from a strong reel:** when the user names or sends a reel they admire, `scripts/study.py` takes the saved file apart and compares yours with it. Read `references/study.md`.

**Emotion.** `feel` reshapes the melody of one line: flat, sad, tender, curious, spark, excited, peak, awe, tense, happy, warm. For a personal story, plan an arc and move everything together: sad lines slow (0.88) with long gaps and `"mood":"low"`, curious `hope`, excited 1.1 and `drive`, a silent beat (`"music":0`) before the payoff, then happy and `joy`; let the colours go from grey to bright too. Use `feel` instead of `pitch`, not both. Keep neighbouring lines in the same family so it sounds like one person. Reword anything the checker mishears.

**Your own voice:** `"voice":"service:NAME"` reads the reel with a voice service on this computer (trained or cloned voice). Read `references/own-voice.md`.

## scenes.js
Canvas 2D in 1080x1920 units; everything in `story/kit.js` is global (its comments are the reference).
- `const hook=(t,a,b,p)=>{...}`: seconds, picture start, picture end, progress 0-1. Draw from `t` only; no `Math.random`, use `rn(seed)`.
- `const CUT=()=>[[hook,'a','cut'],[turn,'b','flash'],[close,'b','whipL','word']]`: function, line id, transition, optional offset in seconds or the spoken word to cut on. Transitions: zoom, pull, spin, page, tear, ink, tiles, glitch, blur, drop, whipL/R/U/D, iris, slash, shutter, flash, fade, cut. Use at least 4 kinds, matched to the story.
- Helpers: `bg P R O L G T` shapes and text, `at` place, `cam` zoom and roll, `rays hills waves fall dots` scenery, `shadow shade` depth, `pixel spr` pixel art, `versus` end card, `word('id','w')` when a word is spoken, `eo back io sg mix` easing.
- Keep faces and important things between y=250 and y=1350, and away from the caption at 1470. Give every picture an entrance, one action timed to a spoken word, and a reaction (shake, burst, highlight).
- If the account shows no people, tell it with objects, places, hands, shadows and type.

## Picture posts and Instagram's trending audio
Read `references/picture-posts.md`.

## Daily or weekly videos, and batches
Read `references/automation.md`.

## Only when needed
`references/loop.md` for the older 10-second paper-cut loop (only if the user asks for it). `references/extras.md` for pixelfx, Manim, Remotion or Blender inserts.

## First use on a computer
If `~/lemo-opuscar` is missing, read `references/setup.md` and set it up with the user.
