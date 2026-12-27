# Picture posts

Same art, no narration: 6-9 pictures people swipe or watch, 15-30 seconds in total, with text in the pictures.

1. `python3 $S new <dir> --photo`, then edit `story.json` (`slides`: `id` and `hold` seconds, 2-3.5; `"tail": 0`) and `scenes.js`.
2. `python3 $S photo <dir> --draft`, look at `out/draft.jpg`, fix.
3. `python3 $S photo <dir>` gives `<slug>.mp4` (1440x2560, silent) and `slides/1.jpg...` (1080x1350).

Keep everything that matters between y=300 and y=1620, because the stills are cropped to 4:5. Shape: cover with the question, one idea per picture, last picture shows all the choices with "Comment 1, 2, 3 or 4".

## Which one to post
| | Music |
|---|---|
| Reel of the pictures (default) | Yes: a track from Instagram's own library can be attached |
| Photo carousel | Not through Buffer. The user has to add music in the Instagram app |

## Attaching a track with Buffer
- `search_instagram_audio` with the channel id: no `query` returns what is trending for that account, a `query` searches the library. The trending list is often very short.
- Pass the chosen result unchanged as `metadata.instagram.audio` on a post of `type: "reel"` with automatic scheduling, with `videoVolume` 0. Instagram picks which part plays.
- Never mix a commercial track into the file itself: only Instagram's library licence covers it.
- You can't hear tracks. Choose by title, artist and length, say so, and let the user listen first. An `originalSound` may be someone talking: don't attach one unheard.
- For a narrated reel with a trending track, use the `-add-your-music.mp4` version, never the full mix.
