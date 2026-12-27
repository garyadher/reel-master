# Real film inside a reel
A second or two of real moving film among drawn pictures stops people, because it is plainly real. Best uses: the 1910s film of a book, a newsreel of the year you are talking about, space, storms, cities, animals. Use 1 to 3 clips in a reel, each for one line, and draw the rest.

`F=<this skill folder>/scripts/film.py`
1. `python3 $F find "frankenstein" --before 1931`: Archive.org and Wikimedia Commons, open licences only. Few, plain words work best.
2. `python3 $F scenes <dir> ia:NAME 200 500`: 24 pictures between those seconds, with their times. Look at `out/film-scenes.jpg`, then go closer with a shorter range.
3. `python3 $F cut <dir> creature ia:NAME 279 2.6`: takes 2.6 s from 279 s. Take 0.3 s more than the picture lasts, and check that the piece has no cut or title card inside it.
4. Draw it in `scenes.js`, with `t-a` as the time since the picture began:
```js
const monster=(t,a,b,p)=>{film('creature',t-a,{zoom:mix(1.05,1.25,p)});shade(.75)};                    // fills the screen
const room=(t,a,b,p)=>{bg('#1b120c');film('mirror',t-a,{x:540,y:800,w:940,h:760,r:18,tone:'sepia'})};   // in a frame
```
`look:[.5,.3]` chooses which part stays in view (across, down), `speed:.7` slows it, `tone` is sepia, bw or cold.

- Old film is wide or square, so filling the screen cuts off the sides: do that with one person or face, and use a frame for a whole room.
- Give a clip the same care as a drawing: a slow push, a word on it, `shade` around it, a transition in and out.
- A film shows actors, not the real event. Say so when it could mislead ("the first film of it, 1910").
- Your own video works too: `cut <dir> goal ~/Movies/goal.mov 12.5 2 --credit "Filmed by me"`.

## Is it really free?
- In the United States a film published 95 full years ago is free: during 2026, anything up to 1930. Other countries often count 70 years from the makers' deaths.
- On Archive.org the uploader picks the licence and is sometimes wrong. A modern film marked "public domain" there usually is not. `cut` prints CHECK when the date alone doesn't prove it: find the owner, or choose another.
- A new restoration or colouring may have its own rights: prefer a plain scan. The sound is never taken, because added music is often newer.
- NASA and other US government films are generally free, but they don't mean the agency supports you.
- CC BY and BY-SA need the maker's name and licence in the caption. `draft` prints CHECK if it is missing.
