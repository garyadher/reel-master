# Several openings, one reel
Most people leave in the first 3 seconds, so the opening is the thing most worth testing. Make the same reel with 2 or 3 first lines, show each to strangers as an Instagram trial reel, and keep the one fewest people skip.

## In story.json
```json
"openings": [
 {"family": "blind test", "replace": 2, "lines": [{"say": "One of these two strikers was better.", "cap": "One of these|two strikers|was *better.*", "shots": [...]}]},
 {"family": "shocking fact", "lines": [{"say": "...", "cap": "...", "shots": [...]}]}]
```
- The normal first line is opening 1. Each entry makes one more video: `<slug>-opening-2.mp4`, `-opening-3.mp4`.
- `replace`: how many of the first lines it takes the place of (default: as many as it has). Speed, voice and music come from the replaced line unless you set them.
- `build` makes all of them. `openings <dir>` makes only the extra ones again. Every other line keeps its recording, transitions and pictures, so only the opening is being tested. Subtitle styles may shift by one.
- In drawn reels (your own `scenes.js`), keep the number of lines the same.

## Writing them
Use a different family from `hooks.md` for each, not three wordings of one idea. Each must lead naturally into the next line, and **the last line must answer all of them**. Every opening needs the same proof as any other line. Show all of them with the script before making anything.

## Testing them
1. One trial reel a day, at the same time of day, same caption and music. Trial reels need about a day to find strangers, and posted together they may reach the same people.
2. Automatic sharing off, so none reaches followers before you have compared.
3. Compare 48 hours after each was posted: skip rate, then shares per 100 views, then average watch time. Compare trials only with trials.
4. `review.py trial <slug> 1 views=210 skip=62 watch=9 shares=3`, the same for 2 and 3. It says when the gap is too small to mean anything: with 200 views each, less than about 10 points is luck.
5. Share only the winner to everyone. Write the winning family into the lessons.
Instagram does not say whether nearly identical trial reels affect each other. Trial reels need a public account: 200 followers for creator or business accounts, 1,000 for personal ones (as reported by Buffer, November 2026).
