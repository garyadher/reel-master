# Reel Master

> **Newer version:** [Instagram Video Skill](https://github.com/garyadher/instagram-video-skill) by Giridhar Venkateswaran makes 15-30 second narrated stories, timed quizzes and picture posts, and includes an LM Studio version. This repository keeps the original 10-second paper-cut loop.

A Claude Code skill that turns **one short script file** into a finished 10-second vertical reel: paper-cut visuals, original music, narration, a seamless loop and an automatic quality check.

![Four example reels](media/preview.gif)

*The four bundled examples, each made from a script of 40 lines or fewer.*

## Why it exists

Coding a reel from scratch looks great but is slow, and the slow part isn't rendering. It's an AI writing hundreds of lines of scene code, looking at it, and fixing it, every time. Reel Master moves that work into an engine written once. Claude writes the idea; the engine does the rest.

The same Sherlock Holmes concept, made both ways:

| | Coded by hand | Reel Master |
|---|---|---|
| Written for the reel | 19.1 KB of scene and music code | 1.7 KB script |
| Preview of all key moments | assembled by hand | one image, about 4 to 10 s |
| Final 1440x2560 build | separate steps | one command, about 15 s |

Times are from one Apple M5 Max and will be longer on other machines. The script is about a tenth of the size; total token use also depends on your prompt and revisions and has not been benchmarked. The hand-coded version is more detailed, which is the trade-off.

## Install

In Claude Code:

```
/plugin marketplace add garyadher/reel-master
/plugin install reel-master@reel-master
```

Or copy `skills/reel-master` into `~/.claude/skills/`.

You also need Node 20+, Python 3, ffmpeg 7+ and Lemo-Opuscar with its voice package:

```sh
git clone https://github.com/lemomo-ai/lemo-opuscar ~/lemo-opuscar
sh ~/lemo-opuscar/plugin/skills/lemo-opuscar/scripts/setup.sh deps voice
```

So far it has been tested on macOS with Apple silicon only.

## Use

Just ask: *"Make me a reel about why Frankenstein isn't the monster."* Or run it yourself:

```sh
R=skills/reel-master/scripts/reel.py
python3 $R new my-reel --from myth     # myth, clues, quote or cut
python3 $R draft my-reel               # checks + one contact sheet
python3 $R build my-reel               # final film; --no-voice for music only
```

## How it works

```
reel.json ──► script checks ──► narration (sped up to fit, or rejected)
    │                               │
    ├──► paper engine ──► 300 frames, 6 browsers in parallel ──┐
    └──► score + effects, from the same beats ─────────────────┴──► mix ──► quality report
```

1. **Everything is timed in beats.** The reel is 16 beats at 96 bpm, which is exactly 10 seconds. `at: 9` means "lands on beat 9", and both the picture and the sound effects read that number, so they can't drift apart.
2. **Layout is automatic.** Text is sized to fit an area kept clear of Instagram's buttons and caption.
3. **The script is checked before rendering.** It flags text that is up too briefly to read, overlapping text, more than three big impacts, a missing opening hook, and a broken loop.
4. **Music is original.** It is synthesised per reel in one of five moods, so there is no track to license.
5. **The final film is measured.** Size and frame count, loudness (-14 LUFS), black frames, loop smoothness, impact timing, and whether speech recognition hears the narration word for word.

A minimal script:

```json
{
 "slug": "my-reel", "look": "crimson-gothic", "scene": "manor", "mood": "sly",
 "items": [
  {"at": 0, "to": 4, "lines": ["Frankenstein", "!is NOT", "the monster"], "say": "Frankenstein is not the monster."},
  {"kind": "stamp", "at": 7, "to": 9, "slot": "mid", "lines": ["He has no name."]}
 ]
}
```

See [SKILL.md](skills/reel-master/SKILL.md) for every option and [extras.md](skills/reel-master/references/extras.md) for custom props and imported clips.

## What it takes from each tool

| Tool | What it's best at | What Reel Master uses |
|---|---|---|
| **Lemo-Opuscar** | Distinctive art styles rendered from code | The paper-cut renderer, narration and loudness mastering. This is the foundation. |
| **video-shotcraft** | Direction: pacing, focus, restraint | Its principles, turned into automatic checks and defaults |
| **librosa** | Measuring music | Confirms impacts land on the beat |
| **pixelfx** | Hundreds of ready-made pixel effects | Optional accents, imported with one command |
| **Manim** | Precise maths and diagram animation | Optional transparent clips |
| **Remotion** | React video, real footage, captions | Not included. Its frames can be imported. |
| **Blender** | Full 3D | Not included. Its frames can be imported. |

## When to use something else

Reel Master is built to be the quickest route to one thing: a short, polished, text-led reel. It does not replace the tools above.

- Longer films, or any of Lemo-Opuscar's dozens of other styles: **Lemo-Opuscar**
- Product demos from real web pages: **video-shotcraft**
- Your own footage, or word-by-word captions: **Remotion**
- Maths explainers: **Manim**
- Realistic 3D: **Blender**

## Good to know

- The narrator is a computer-generated voice. Platforms have their own rules on labelling AI audio, so check them before posting.
- The checks can't judge whether the music and voice sound good. Listen once before you post.
- Check your facts and quotations. The tool can't.

## Contributing

Issues and pull requests are welcome. New looks go in `engine/looks.js`, scenes in `engine/scenes.js` and hero props in `engine/heroes.js`. Please include a draft contact sheet.

## License

MIT. See [NOTICE.md](NOTICE.md) for credits and third-party licenses.
