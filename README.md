# Reel Master

**Type one sentence. Get a finished vertical video.** Script, voice, animation, captions, music and quality checks, made on your own computer by Claude.

Created by **Giridhar Venkateswaran**.

![Example videos made with the skill](media/preview.gif)

> "Make a Sherlock Holmes quiz with 5 questions that get harder."

That is the whole prompt. You get a 1440x2560 MP4 and a caption, ready for Instagram Reels, TikTok or YouTube Shorts.

## No paid video tools

You don't need Seedance or another AI video generator, a stock library, a voice subscription, a music licence or an editing app. The pictures are drawn by code, the music is composed for each video, and the voice runs on your computer. No credits are used up, and there is no watermark.

You do need Claude (this is a Claude skill), or the [LM Studio version](https://github.com/garyadher/instagram-video-skill/tree/main/lm-studio), which uses a free model running on your own machine.

## What it makes

| | |
|---|---|
| **Timed quizzes** | 5 questions, each harder. The voice reads each one in full, a 3-second timer ticks, the answer lands. Fonts, colours and pictures match the subject |
| **Narrated stories** | One surprising fact in 15-30 seconds, with a new picture for every thought |
| **Picture posts** | 6-9 swipeable images, plus a silent reel ready for a trending track |
| **Whole series** | A week of videos in one request, each with a different look, voice and transitions |

Inside every video:
- 19 transitions: page turns, ink, tears, glitch, zoom, spin and more
- 100 transition sounds made by code, varied in every video instead of a whoosh on every cut
- Two versions of every video: the full mix, and voice with transition sounds only, so you can add a trending track
- Moving type, counters, charts, arrows, highlighters, confetti and countdown timers
- About 120 ready-made drawn objects, 17 quiz rooms and 7 quiz themes. Claude can draw new ones
- 8 narrator voices, with speed and pitch directed line by line
- Captions timed to the spoken words
- Original music in 8 moods
- Automatic checks for length, loudness, black or frozen frames, pacing, and whether the narration can be understood

## Install

**Claude Code**
```
/plugin marketplace add garyadher/reel-master
/plugin install reel-master@reel-master
```
Or copy `skills/reel-master` into `~/.claude/skills/`.

**One-time setup.** Say *"Set up Reel Master"* and Claude will walk you through it. You need Node 20+, Python 3.10+, ffmpeg 7+ and the free Lemo-Opuscar library:
```sh
git clone https://github.com/lemomo-ai/lemo-opuscar ~/lemo-opuscar
sh ~/lemo-opuscar/plugin/skills/lemo-opuscar/scripts/setup.sh deps voice
```

**LM Studio** (local model, no Claude): see [the LM Studio folder](https://github.com/garyadher/instagram-video-skill/tree/main/lm-studio).

## How to prompt it

Start simple:
- *Make me a reel about why Frankenstein isn't the monster.*
- *Make a hard quiz about ancient Rome.*
- *Turn this quote into a reel: "..."*
- *Make a carousel: which classic house would you spend a night in?*

Add direction when you want it. **Subject + format + mood + who it's for** works well:
- *Make a 25-second reel about how coffee reached Europe. Vintage map style, calm British voice, for coffee lovers.*
- *Make a Jane Austen quiz. Soft paper look, easy first question, a last question only real fans will know.*
- *Make a reel about the Antikythera mechanism. Dark and mysterious, end with a question people will argue about.*

Change it in plain words:
- *Make question 4 harder.* / *Use a deeper voice.* / *The third picture should be a ship in a storm.* / *Give me three different hooks.*

## Automate it

- *Plan and make 7 reels on Greek myths, one per day, each in a different style.*
- *Every morning at 7, make one quiz from the topics in topics.txt and save it to my Reels folder.*
- *Make next week's videos, then schedule them with my Buffer connection. Show me the dates first.*

Recurring jobs use Claude's scheduled tasks and need your computer to be on. The skill makes the files. Posting needs a scheduler you have connected yourself.

## How it works

```
your sentence -> story.json + scenes.js -> voice -> word timings -> music + drawing -> checks -> MP4
```

Claude writes two short files. The kit does the rest. A quiz needs only the first file:

```json
{"ask": ["Where does Holmes", "keep his tobacco?"], "answer": "A PERSIAN SLIPPER",
 "level": "TRICKY", "room": "study", "object": "pipe"}
```

You can also run it by hand:
```sh
S=skills/reel-master/scripts/story.py
python3 $S new my-quiz --quiz     # or --photo, or nothing for a story
python3 $S draft my-quiz          # voice, timing and one sheet of every picture
python3 $S build my-quiz          # the finished video
```

## New in 2.0

- Narrated 15-30 second stories with a new picture for every thought, moving type, charts and 19 transitions
- Timed quizzes: whole question read aloud, 3-second timer, 7 themes, 17 rooms, about 120 drawn objects
- Picture posts for carousels
- Automatic pacing, loudness and narration checks
- The original 10-second paper-cut loop is still here: ask for "the 10-second loop"

The same engine, packaged with an LM Studio version, is at [Instagram Video Skill](https://github.com/garyadher/instagram-video-skill).

## Good to know

- Tested on macOS with Apple silicon only. Linux should work but hasn't been tried. It can't render inside a phone app.
- The style is illustrated motion graphics, not realistic footage or people.
- The voice is computer-generated. Each platform has its own rules on labelling AI content, so check them.
- Claude is told to check facts against sources, but read the script before you post. Listen once too: the checks can't judge taste.
- For books, films and brands you don't own, stick to facts and your own drawings.
- No tool can promise views. This one makes it quick to try more ideas.

## License

MIT, © 2026 Giridhar Venkateswaran. If you share or build on it, keep the license notice. Credits for other projects are in [NOTICE.md](NOTICE.md).
