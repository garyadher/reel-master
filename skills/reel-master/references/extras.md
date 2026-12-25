# Extras
All outside tools enter the same way: transparent frames packed into one sheet, placed as a `clip` item.
`{"kind": "clip", "src": "<name>", "at": 9, "to": 11, "w": 0.1, "x": 0, "y": -0.03, "in": "none"}`

- **pixelfx:** `reel.py asset <dir> spark pixelfx explosions/firework-burst`. List effects with `node ~/.claude/plugins/cache/pixelfx/pixelfx/*/tools/list.mjs | grep <word>`. Pixel art against cut paper is a deliberate contrast: use it once.
- **Manim** (graphs, formulas, geometry): render with a transparent background, `manim -t -qh scene.py Name`, then `reel.py asset <dir> graph frames <file.mov>`. Keep it under 3 s.
- **Remotion / Blender / anything else:** export a PNG sequence with alpha, then `reel.py asset <dir> name frames <folder>`. For real footage, or word-by-word captions on a talking video, use Remotion for the whole film instead.

## custom.js: a hero that isn't in the list
Set `"custom": true` and write `<dir>/custom.js` (aim for under 40 lines):
```js
export default ({ E, U, L, B, sheet, glowing, lib }) => {
  const m = sheet({ w: .1, h: .1, y: -.04, z: .006, U, ...glowing(x => { x.fillStyle = L.accent; x.beginPath(); x.arc(0, 0, .03, 0, 7); x.fill(); }) });
  E.add(m);
  return [{ update: (t, w) => { m.visible = t < 4 * B; m.rotation.z = .1 * Math.sin(w * 2); } }];
};
```
Canvas units are metres, y up. `x` is a normal 2D canvas context. Use whole multiples of `w` so it loops. `L` holds the look's colours. Silhouettes read best: 1 to 3 flat shapes.
