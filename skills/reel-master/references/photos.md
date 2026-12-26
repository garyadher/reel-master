# Reels about a real person, with real photos

**Length:** set `"max": 48` in `story.json` for a tribute of about 45 s. Everything else stays 15-30 s.

**One voice.** Use one narrator, one speed and one mood of voice from the first line to the last, and set `"one_voice": true` so the check does not ask for variety. Changing the voice style from line to line makes a true story hard to follow. Let the music (`mood` per line), the pictures and the words carry the feeling. Write full, connected sentences.

**Little-known facts win.** Open with a shocking true fact most fans have not heard, and keep such facts coming. Read past the opening of the source: childhood, trials, rejections, injuries, rows, habits. Check every fact. Be fair: no rumours, no insults.

**Finding photos (Wikimedia Commons).**
- Look in *categories* ("Category:<Name> in 2008"), not plain search: `generator=categorymembers`, `prop=imageinfo`, `iiprop=url|size|mime|extmetadata`.
- Keep only public domain, CC0, CC BY and CC BY-SA. Save file name, author, licence and date.
- One request at a time, over a second apart; wait longer after a 429. Use standard thumbnail widths (960, 1280, 1920).
- Make a contact sheet and look: right person, alone, right shirt and year. Use a photo only for what it shows. No photo of the moment? Draw it (ball in the net, card, cup, chart).
- Credit the authors and licences in the caption, and say the photos were edited.

**The look.** Cut the person out, keep only the largest connected shape, turn it to contrasty black and white, keep one colour (the team's), and add a 12 px off-white sticker edge. Big words behind the head, never across the face. Change the picture 1-3 times a sentence, on a spoken word.

The LM Studio version does all of this with `find_photos`, `prepare_photos` and `create_photo_reel` (`kit/photos.py`, `kit/photo_scenes.js`).
