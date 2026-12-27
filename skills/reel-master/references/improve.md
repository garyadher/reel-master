# After every video: judge it, fix it, carry the lesson forward
`R=<this skill folder>/scripts/review.py`. Run with the same Python as the voice tools (it needs numpy).

1. **Before the script:** `python3 $R open` shows unanswered lessons and the hook families used last. The new video must answer each lesson.
2. **After `build`:** `python3 $R measure <dir>` (it also warns when a picture repeats, or was used in an earlier video), then look at `out/flow.jpg` (2 pictures a second) as a stranger scrolling past.
3. **Write `<dir>/review.json`:**
```json
{"hook": "family name from hooks.md",
 "scores": {"stop": [7, "what you saw, and at which second"], "hold": [6, "..."], "payoff": [8, "..."], "share": [6, "..."],
            "clear": [8, "..."], "picture": [8, "..."], "sound": [7, "..."], "audience": [7, "..."], "mirror": [6, "..."]},
 "improve": [{"weak": "the logo at 2 s adds nothing", "fix": "cut it, use a badge", "when": "now"},
             {"weak": "opening line is 4 s", "fix": "7 words next time", "when": "next"},
             {"weak": "...", "fix": "...", "when": "next"}],
 "compared": "which strong reels you held it against, and what they do better",
 "answers": {"L1": "done: opening is 2.8 s"}}
```
4. **Fix every "now" item, rebuild and measure again.** Two rounds at most, then deliver.
5. `python3 $R log <dir>` saves it. It refuses fewer than 3 improvements, a score with no reason, or an ignored lesson. An answer that starts with `done` or `dropped` closes the lesson; anything else keeps it open.
6. **When results exist** (3 to 7 days later): `python3 $R stats <slug> views=1000 shares=20 likes=50 avg_watch=6 skip=45 "drop=0:05 logo"`, then `board`.

## The scores (1 to 10, 5 is an ordinary reel in your feed)
stop: would a stranger stop. hold: a reason to stay at every 5 seconds. payoff: the end earns the start. share: who would send it, and why. clear: understood on mute and by ear. picture: art, movement, nothing cut off. sound: voice, music, effects. audience: made for the people who actually follow you. mirror: the lines sound like the viewer's own thoughts, not a presenter (hooks.md).
- Score against strong reels on the same subject, not your last one: study two or three first (study.md). Above 8 needs proof.
- You can't hear the voice: base `sound` on the checks and say so.
- **Your score is a guess until real numbers arrive.** When they disagree, the numbers are right: write down which part you misjudged.

## Reading the real numbers
| Number | Points at | Fix |
|---|---|---|
| Skip rate (left in the first 3 s) | first picture, first line | new hook family |
| A step down in the retention graph | the picture at that second | cut it or put a surprise there |
| Average watch time falls, skip rate fine | the middle | fewer beats, open question sooner |
| Shares per 100 views | the feeling, the argument | hooks.md, "Send" and "Argue" |
| Follows per 1,000 views | ending, series | a clearer reason to return |
The retention graph and skip rate are in the Instagram phone app: open the reel, View insights. The website may leave them out. Under a few hundred views, one reel proves nothing: look for the same thing in several.
