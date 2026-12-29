# Transition sounds and the two versions

`score.py` chooses the sounds between pictures itself. You normally write nothing.

- 100 sounds in 16 families, made by code in `story/sounds.py`: camera, film, vinyl, impact, riser, glitch, pop, interface, paper, light, metal, hands, football, nature, machine, air. List them with `sounds.py list`; hear them with `sounds.py sheet out.wav`.
- About one sound every 4 seconds, never the same one twice in a video, at most one whoosh in 25 seconds. **Most cuts stay silent.** A whoosh on every cut is the most common complaint about short videos.
- Each sound fits its cut: paper for a page turn, a glitch for a glitch, a click for a hard cut.
- **The voice always comes first.** Every other sound steps back while someone speaks, most of all under the first word of a line, and a quiet first word is lifted. `"sound_level"` in `story.json` sets how loud transitions are in the version without music: 1 = as loud as the voice, 0.6 is standard.
- `"sounds": 6` in `story.json` sets the number, `"sounds": 0` turns them off.
- `fx` on a line is for things that happen on screen (a card, a goal, a coin), on 2 or 3 lines. Any of the 100 names also works in `fx`. Extra ones are dropped.

**Two versions by default** (one if `versions` says `plain` or `music`, see SKILL.md). `build` saves `<slug>.mp4` (voice, music, sounds) and `<slug>-add-your-music.mp4` (voice and transition sounds only). Send the user both. The second is for adding a track in the Instagram app.

**Never repeat a picture.** Each drawn picture or photo appears once in a video. Don't cut from a picture to a close-up of the same picture: viewers see a flash of the same image. Keep a list of photos used in earlier videos and don't use them again.
