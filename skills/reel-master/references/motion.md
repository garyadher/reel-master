# Motion graphics

## What tends to work
- One accent colour, small plain text with one big word, focus brackets, floating cards, lines drawing out to labels.
- A newspaper or letter slides in, the camera pushes to one line, a highlighter marks it. Maps, counters, dials, paper cut-outs, blurred objects in front.
- Captions of one to three words, italic serif for the word that matters.
- The first 3 seconds need a number, a stamp or a reversal.

## Tools (k is 0-1, usually `sg(t,start,end)`)
| | |
|---|---|
| `mo.type(s,X,Y,px,col,font,k,how)` | text entrance: rise, blur, slam, keys, wave. Fonts HN, HM (Helvetica), BO (Bodoni italic) |
| `mo.odo(n,X,Y,px,col)` / `mo.num(a,b,k)` | rolling digits / counting text |
| `mo.draw(pts,k,col,w)` / `mo.arrow(...)` | line or arrow that draws itself; draw returns its tip |
| `mo.mark(X,Y,w,h,k)` / `mo.frame(X,Y,w,h,k,col)` | highlighter / focus brackets |
| `mo.flip(X,Y,w,h,angle,front,back)` | card or book turning in 3D; wrap in `at` to resize |
| `mo.burst` `mo.spokes` `mo.ring` | confetti, impact lines, shock ring |
| `mo.bar` `mo.donut` | charts |
| `mo.shake(t,t0)` `mo.bump(t,[times])` | impact: feed to `cam` |
| `mo.grid` `mo.light` `mo.soft(px,f)` | graph paper, drifting window shadows, blurred foreground |

## Transitions by meaning
page: turning to the past. tear: a reversal. zoom: going into detail. pull: stepping back to the question. ink: mood or beauty. tiles: numbers, lists. glitch: a shock. spin: surprise. drop: a new exhibit. blur: memory. leak: warmth, a new chapter (a light flare over the cut). whip: next item.

## Traps
- Whisper writes spoken numbers as digits, so `word('h','thirty')` misses. Use `A.h+.5` or `Z.h-.35`.
- `mo.flip` faces must fill their w x h. `mo.soft` on detailed drawings is slow.
- In `look`, check a frame inside each transition as well as the settled pictures.
