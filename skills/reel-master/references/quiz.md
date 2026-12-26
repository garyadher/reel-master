# Book quiz reels
Five questions, each harder. The voice reads the whole question, a 3-second timer ticks, then the answer appears. 30 s at most.

`python3 $S new <dir> --quiz` gives a finished example (Sherlock Holmes). Edit `story.json` only; `scenes.js` stays one line: `const CUT=()=>QUIZ.cuts();`

## story.json
`style.finish`: `candle` for storybook and gaslight, `film` for the rest, `neon` for scifi, `clean` for chalk.
Top level `quiz`: `theme`, `title` (big, 26 letters at most), `sub`, `hook` (two short lines), `room` and `object` for the opening, `pill` (the button-shaped line: a verdict or dare), `next` (last line on the score card: what tomorrow reveals), `mix` (0-5, a different set of transitions), `tone` (1-5).
First line: the hook, spoken: a ridiculous true fact that the last answer explains (`references/attention.md`), 7 words at most, speed 1.0-1.08. Last line: `"say": "", "hold": 1.0`, the silent score card.

Each question line:
| Field | |
|---|---|
| `ask` | the question in two lines. **It is spoken in full, word for word.** 7 words or fewer, 9 at most |
| `answer` | on screen only; 24 letters at most |
| `level` | EASY, WARMING UP, TRICKY, HARD, TRUE FANS ONLY. Hard quiz: TRICKY, HARD, VERY HARD, BRUTAL, TRUE FANS ONLY |
| `room` `object` | where it happens and what people look at while they think |
| `reveal` | what the object turns into with the answer (one name or a list) |
| `many` | when the answer is a number up to 40: that many small ones fly out |
| `colors` | recolour the object: `{"m":"#fff"}`. Keys k outline, m main, a accent, s second, l light |
| `tone` `size` `cut` | palette 1-5, object scale, transition into it |
| `speak` | how to say it, if the voice mispronounces a name |
| `last` | `true` on number 5: heartbeat and red timer |

Ticks, answer sound and pauses are automatic. `think` is 3 and never less. If the reel is too long the kit reads slightly faster; if it still says CHECK, shorten the questions. Never cut a question or the timer.

## Themes, rooms, objects
- Themes set the font, card, colours and progress lights: `storybook` (magic, fantasy), `gaslight` (detectives, Victorian), `deco` (1920s, Christie), `regency` (Austen, romance), `scifi`, `chalk` (school), `poster` (adventure, sport).
- Rooms: stage, tower, street, shop, shelves, classroom, hall, forest, vault, pitch, lab, sea, study, chess, city, space, hills. Use at least 3 in one quiz.
- Objects: about 120. List them: `grep -oE "^ [a-z_0-9]+:" story/objects.js`.
- Something missing? Add it in `scenes.js` above `CUT`: `ART.OB.name=t=>{...}`, `QUIZ.rooms.name=(t,c,r)=>{...}`, `QUIZ.themes.name={...}`.

## Rules
- The picture must not give the answer away before the timer ends. Use `"object": "question"` or a neutral object, and put the answer in `reveal`.
- The object must match the book: colour and shape too (a silver coin for silver, a white unicorn).
- One clear, short answer per question. If two answers could be defended, ask something else.
- Check every answer against the book or a reference that cites it, since films differ. Put it in `sources`.
- Draw everything from scratch: no film stills, actors' faces, studio logos or logo lettering. For books in copyright, ask facts, don't quote, and say "unofficial fan quiz" in the caption.
- Don't ask for a score or a comment. End on a verdict and the next quiz's unanswered question.
- A series: give each quiz another theme, voice, `mix` and subject, and never reuse a question.
