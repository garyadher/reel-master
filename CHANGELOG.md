# Changelog

## 2.7.2 (2026-12-28)
- The voice is now clearly louder than every other sound. Transitions, effects and music step back while someone speaks, most of all under the first word of a line.
- The start of a line is no longer trimmed so tightly, and a quiet first word is lifted.
- `"sound_level"` is now 0.6 by default (it was 1.15). Set it higher for louder transitions.

## 2.7.1 (2026-12-27)
- Clearer, general examples in `references/hooks.md`.

## 2.7.0 (2026-12-27)
- Real film in a reel: `scripts/film.py` searches Archive.org and Wikimedia Commons for freely licensed film, shows its scenes and cuts only the seconds you need. Draw it with `film('name',t-a)`. `draft` warns when a clip is too short or a credit is missing. See `references/film.md`.
- Study a reel you admire: `scripts/study.py` measures its cuts, pace, opening and words from a saved file, and puts your reel beside it. See `references/study.md`.
- `review.py measure` warns when two pictures look the same, or when one was already used in an earlier video. It decodes the video once instead of three times, so it is faster than before.

## 2.5.0 (2026-12-26)
- 100 different transition sounds, made by code. Each video uses 5 to 10 of them, never the same one twice, with at most one whoosh in 25 seconds, and leaves most cuts silent. See `references/sounds.md`.
- `build` saves two versions: everything, and `-add-your-music.mp4` with only the voice and transition sounds.
- The same picture is never shown twice in a video.

## 2.4.0 (2026-12-26)
- `"voice": "service:NAME"`: narrate a reel with your own trained or cloned voice, through any local voice service in the OpenAI speech format. See `references/own-voice.md`, which links to a free trainer.

## 2.3.0 (2026-12-26)
- `references/photos.md`: reels about a real person with free, credited photos, one steady narrator and little-known facts.
- `"max": 48` for a longer tribute, `"one_voice": true` for one narrator.
- New transition `leak` (warm light flare) and music mood `gramophone`.
- A 3D object at zero size no longer stops the render.

## 2.2.0 (2026-12-25)
- `references/attention.md`: how to stop the scroll, hold people to the end and give a reason to follow. `draft` checks the opening, the plan and the ending; `build` checks that every word of the opening line is understood.
- `style.finish`: light, glow, surface and colour on every frame (film, paper, candle, neon, clean).
- Real 3D books, coins and your own objects (`d3.*`, three.js).
- A quiz never speeds up its opening line. Older projects look exactly as before.

## 2.1.0 (2026-12-25)
- Emotion in the voice: give a line a `feel` (sad, curious, excited, happy and more).
- Music that changes mood during a video: give a line its own `mood`. New moods: low, hope, joy.
- `vol` per line. Older projects sound exactly as before.

## 1.0.0 (2026-12-25)
- First release: 6 looks, 6 scenes, 7 hero props, 5 moods, 4 example scripts, draft and build commands, quality report, pixelfx and Manim import.
