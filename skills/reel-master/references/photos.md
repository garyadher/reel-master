# Reels about a real person, with real photos

**Length:** set `"max": 48` in `story.json` for a tribute of about 45 s. Everything else stays 15-30 s.

**One voice.** Use one narrator, one speed and one mood of voice from the first line to the last, and set `"one_voice": true` so the check does not ask for variety. Changing the voice style from line to line makes a true story hard to follow. Let the music (`mood` per line), the pictures and the words carry the feeling. Write full, connected sentences.

**Little-known facts win.** Open with a shocking true fact most fans have not heard, and keep such facts coming. Read past the opening of the source: childhood, trials, rejections, injuries, rows, habits. Check every fact. Be fair: no rumours, no insults.

**Finding photos.** Match and action photos beat portraits. Besides Wikimedia Commons, search Flickr through Openverse (`https://api.openverse.org/v1/images/?q=...`, no key). Never take press or agency photos from an image search: they are protected on Instagram too, even on a channel that earns nothing. Non-commercial licences are fine only if the channel earns nothing.
- Look in *categories* ("Category:<Name> in 2008"), not plain search: `generator=categorymembers`, `prop=imageinfo`, `iiprop=url|size|mime|extmetadata`.
- Keep only public domain, CC0, CC BY and CC BY-SA (and non-commercial ones as above). Save file name, author, licence and date.
- One request at a time, over a second apart; wait longer after a 429. Use standard thumbnail widths (960, 1280, 1920).
- Make a contact sheet and look: right person, alone, right shirt and year. Use a photo only for what it shows. No photo of the moment? Draw it (ball in the net, card, cup, chart).
- Credit the authors and licences in the caption, and say the photos were edited.

**The look.** Cut the person out, keep only the largest connected shape, turn it to contrasty black and white, keep one colour (the team's), and add a 12 px off-white sticker edge. Big words behind the head, never across the face. Show a wide match photo whole, in full colour, in a white frame over a blurred copy. Add one table of official statistics with its source. Change the picture once or twice a sentence, on a spoken word, always to a different picture.

The LM Studio version does all of this with `find_photos`, `prepare_photos` and `create_photo_reel` (`kit/photos.py`, `kit/photo_scenes.js`).

## Depth
`depth.py install` (in the `story` or `kit` folder, 99 MB once, Depth Anything V2 Small, Apache 2.0) lets the camera move inside a whole photo: players in front slide past the crowd behind. The `action` and `place` scenes of the LM Studio photo reels then use it by themselves. `"depth": false` in story.json turns it off.
