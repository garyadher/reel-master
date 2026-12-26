# A rich picture
Flat colour on a flat ground looks cheap at any resolution. Give every frame light, depth and a surface.

## 1. Finish (always on for new videos)
`"style": {"finish": "film"}` lights and grades the whole frame on the graphics card. Output is already 1440x2560, above Full HD.
| Look | Use for |
|---|---|
| `film` | the default: soft glow, warm lights, cool shadows, gentle vignette |
| `paper` | collage, letters, old books: raised edges, paper fibre under a raking light |
| `candle` | night, fire, magic, mystery: strong glow, warm pool of light, faint rays |
| `neon` | city, sci-fi, comedy: big glow, colour at the lens edge |
| `clean` | white backgrounds, diagrams |
Tune one thing: `{"look": "film", "glow": 0.9}`. Keys: glow, relief, pool, rays, warm, con, fringe, vig. Glow comes only from bright, saturated colour in dark surroundings, so paint lamps, gold and fire vividly and keep paper pale. Pixel art: leave `finish` out.

## 2. One real 3D object
Put `const USE3D=1;` at the top of `scenes.js`, then draw it like any shape:
- `d3.book(X,Y,size,{ry,rx,open,color,cover:(w,h)=>{...},inside:(w,h)=>{...}})`: a hardback with page edges. `cover` and `inside` are drawn with the usual helpers on 600x860. `open` 0-1 opens it.
- `d3.coin(X,Y,size,{ry,rx,color,face:(w,h)=>{...}})`: face drawn on 512x512, dark lines on nothing.
- `d3.show(X,Y,size,'key',THREE=>object,obj=>pose)`: anything else, about 2 units tall. Use `MeshPhysicalMaterial`, bevelled edges, `castShadow`.
- Give each different object its own `id`. Turn it slowly through 30-60 degrees so the light slides across it. Always paint a blurred dark ellipse where it stands, or it floats.
- Save it for the hook or the payoff.

## 3. Depth in 2D
Three layers: something blurred and dark close to the lens (`mo.soft`), the subject, a softer background. Move them at different speeds. Fill the frame: subject 55-80% of the width.

## 4. Movement like a professional edit
- Cut while things are moving; start the next picture already moving. Mostly hard cuts, fades rarely.
- Arrive fast and settle gently (`eo`, `back`); leave by speeding up (`ei`).
- Prefer moving, scaling or turning into place over fading in.
- Hold the final card about a second.

## Check
Look at `out/draft.jpg` small. Every frame should have one bright place, one dark place and one thing you want to touch. Read every caption: if the light softens a letter, lower `glow`.
