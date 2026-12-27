# Hooks: stop them, keep them, make them send it
The job of a reel is attention: people stop, stay, and send it to someone. If an idea can't do that, change the idea before drawing anything. Write five openings from **five different families** below, keep the strongest, and don't use the same family twice in a row (`review.py open` lists the last ones used).

## Test every idea first
1. **Stop:** would a stranger think "wait, what?" or "no way" within 3 seconds?
2. **Stay:** what do they still not know at second 5, and again at second 15?
3. **Send:** finish "They'd send this to ___ because ___."
4. **Argue:** can a reasonable person disagree? What would they type?
Two weak answers mean a new idea, not better pictures.

## The mirror: the viewer should feel they are talking to themselves
A reel doesn't deliver information. It says what the viewer is already thinking, a beat before they think it, so the argument feels like their own.
1. **Write their thoughts first.** Beside each line, write what goes through their head on hearing it: "No chance." "Hang on." "Fair, actually." "So why did nobody say that?" The next line is that thought, or the answer to it.
2. **Walk the inner argument:** instant reaction, doubt, excuse, evidence, uncomfortable agreement, new view.
   "Him? Over *him*? / No. / Well... count the goals. / Fine, goals. But assists? / Oh."
3. **Use thinking language:** short, unfinished, "wait", "but then", "I suppose". Mostly no "did you know" and no "let me explain". "You" only when it names something they really do.
4. **Let the picture hold the evidence and the voice hold the thought.** If both say the same thing, cut one.
5. **Leave the last step to them.** Put the final two pieces side by side and stop. A conclusion people reach themselves feels like theirs, and they pass it on.
6. **Name the private feeling nobody says aloud:** the guilty pleasure, the grudge, the thing they defended for years.
Test: read it without the pictures. Does it sound like a presenter, or like someone's own head? Rewrite every presenter line.
Mirror real thoughts with true facts. Don't press on fear, shame or grief, and don't tell people what is wrong with them.

## Families
| Family | Shape | Why it works |
|---|---|---|
| Shocking fact | "They jailed her for a poem." | Surprise stops the thumb, the missing reason holds it |
| Bold claim, then admit it | "X was better than Y. I know. Even I feel silly saying it. Now look at this." | The claim starts the argument, the admission disarms "that's ridiculous", "now look" opens a question |
| Head to head | "X or Y? I'm taking X, and it isn't close." | Everyone already has a side |
| Blind test | "Career A: 12 books, no prizes. Career B: 3 books, 9 prizes. Now guess who is still read." | They commit before they know, then need the reveal |
| You were told wrong | "He never said that line." | Corrects something they believe |
| Verdict first | "They are officially finished. Here's the table." | A blunt judgement with proof already on screen |
| A rival's words | "The best midfielder he ever saw? He didn't pick himself." | Praise from the other side can't be called bias |
| Odd number | "Nine hundred days. One sentence written." | Concrete, and sounds impossible |
| Mock rules | "Three new rules for this team. Rule one..." | Joke plus a list people want to finish |
| Small thing, huge result | "One broken bone changed three seasons." | The gap between cause and effect |

## Bold claim, then admit it: how to do it well
1. **Claim** (2 s): short, a side taken, no "maybe".
2. **Admission** (1.5 s): say what the viewer is thinking. "I know how that sounds." Mean it, don't wink.
3. **Turn** (1 s): "But look at this." Then the strongest proof, on screen at once.
4. **Fair point to the other side** in the middle: name their best argument and answer it. It makes the rest believable.
5. **Last line** returns to the claim, a little stronger or more personal.
Change the wording of the admission every time. The third "hear me out" is a tic.

## Comparisons
- Pick a rival people love, not an easy win. Choose the measure where your side truly wins, and say what it is: "goals and assists together", never just "better stats".
- Say the catch out loud (more games played, a different role). Someone will comment it anyway, and it is stronger coming from you.
- Compare the work, never the person's looks, family, health, nationality or private life.
- Both names and both numbers on screen within 4 seconds.
- Totals of anyone still playing change: check them the same day.

## Two temperatures
**Hot** (sport, rankings, rivalry): everything on this page. **Warm** (books, authors, history, a quieter personal channel, and its picture posts): the same shapes, lower voice. The surprise comes from the fact, the opinion is gentle, the admission is a small confession.
| Family | Warm version |
|---|---|
| You were told wrong | "That famous line isn't in the book." Often the strongest one for books |
| Bold claim, then admit it | "I think the villain was right. I feel a bit guilty saying it." |
| Head to head | "Two sisters. Only one of them wrote the braver book." |
| Blind test | "One of these openings is from 1813. Which one?" |
| Small thing, huge result | "A dog ate half of the first draft." |
| Confession | "I finished it, and then I sat in the car for ten minutes." Only if it really happened to the author |
Never call a book bad to win attention, never insult readers for their taste, never spoil a recent ending. Love for the book must be obvious.
**Picture posts:** slide 1 is the hook alone, readable in one second. Slide 2 deepens it instead of explaining it. One idea a slide, the answer on the second-to-last, and a last slide someone would save or send to one particular friend.

## How far to push
- A small amount of controversy gets people talking; past a middle point it makes them uncomfortable and they go quiet (Chen and Berger 2013). Sport, taste and rankings are the right heat.
- An opinion may be outrageous. A fact may not be wrong. Never present an opinion as a statistic.
- Posts about "the other side" are shared more (Rathje 2021, political posts). Use it for playful rivalry, never contempt for a group of people.
- No real tragedies, abuse, or rumours about real people. No claim the video doesn't back up.

## Getting past 3 seconds, and to the end
- Frame 1 already shows the subject, the words and some proof (a score, a table, two faces). Something moves at once.
- **No title card, logo, greeting or series name as a separate picture.** Put the series name in a small badge over the story.
- The second surprise comes by second 5. Order facts by surprise, not by date.
- **Subtitles move.** Change place, font and size with the moment instead of one box in one spot: a small box for plain words, big italic for feeling, heavy capitals for the hit. Two or three looks a video, never a new one for every word. Each must be readable in a glance, clear of faces, other text and the app's buttons, and up for at least 0.3 s. In `story.json`: `"capLook":[{"y":1440,"cap":"serif","px":124},{"y":330,"cap":"block"}]`, one entry per chunk of `cap`. Seen in strong reels, not proven to raise retention.
- Give them something to track: a route, a countdown, a running score, a list of three. People stay to see it filled in.
- **Crisp lines, no dead air.** About 5 to 14 words, one thought, no "and the... and the..." chains: "He scored an overhead kick against us. Our parents clapped." The engine cuts gaps inside a sentence to 0.1 s and leaves a short breath, 0.3 s at most, after one. `"pauses":"keep"` on a line keeps a silence you really want; one per video. But crisp never means cryptic: every line must make full sense to someone who hears it once and does not know the story. Say who did it, what happened and why it matters, in a real sentence. Never put two or three fragments in a row. Bad: "For United. On his nineteenth birthday. Forty nine games. Gone." Good: "Arsenal were unbeaten in forty nine games. On his nineteenth birthday, Rooney scored as United ended that run."
- **Script first.** Show the full script, length and caption, and wait for a yes before any voice or picture is made. After a change, show it again. Only an unattended scheduled run, or a user who says to skip it, goes straight on.
- Each beat answers one question and opens the next with "but" or "so".
- Keep the best proof for the last 5 seconds and let the end lead back to the first line.

## What this rests on
Chen and Berger 2013 (controversy); Berger and Milkman 2012 (strong feelings are shared more); Rathje and others 2021 (out-group posts); Eisend 2006 and Küster and Eisend (admitting the other side makes a speaker more believable, though not always more liked); research on "stealing thunder" (saying the awkward thing first, mostly helps). None of it was measured on Reels, and nobody tested the phrase "I know this sounds crazy". Treat these as starting points and trust your own numbers.
