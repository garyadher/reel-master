// Reel player: reads reel.json, builds one paper stack, renders any time t of a seamless 10 s loop (96 bpm, 16 beats).
import * as THREE from 'three';
import { Pipe } from './post.js';
import { stage } from './stage.js';
import { sheet, skyPanel, moon, text, paint, tex } from './paper.js';
import * as lib from './lib.js';
import { LOOKS } from './looks.js';
import { buildScene, buildDesk } from './scenes.js';
import { HEROES } from './heroes.js';
const { mulberry, lerp, clamp, seg, ss, eo, ei, back, track, TAU } = lib;
const spec = await (await fetch('reel.json')).json(), B = 60 / 96, DUR = 10, W = innerWidth, H = innerHeight;
const S = +(new URLSearchParams(location.search).get('ssaa') || 1.5);
window.DUR = DUR; const L = { ...LOOKS['night-teal'], ...(!spec.look || LOOKS[spec.look] || console.warn('unknown look ' + spec.look)), ...(spec.colors || {}) };
const seed = [...(spec.slug || 'reel')].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7);
const renderer = new THREE.WebGLRenderer({ canvas: document.getElementById('c'), antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: true });
renderer.setPixelRatio(S); renderer.setSize(W, H, false); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.VSMShadowMap;
renderer.toneMapping = THREE.NoToneMapping; renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
const pipe = new Pipe(renderer, W, H, S);
await Promise.all([document.fonts.load('40px Abril', 'E'), document.fonts.load('800 40px Playfair', 'E')]);
const F = spec.font === 'playfair' ? 'Playfair' : 'Abril', WT = F === 'Playfair' ? '800' : '', CREAM = '#fbeed2', INK = '#1b1418', ONACC = (c => .3 * c.r + .59 * c.g + .11 * c.b > .3 ? '#1b1418' : '#fbeed2')(new THREE.Color(L.accent)), PAPER = '#f6e6c4';
const E = stage({ bg: L.sky[0], light: [0, -.045, -.13], lightR: .13, lightCol: '#ffd9a0', key: 2.3, amb: .75, ambCol: L.amb, keyCol: L.key, keyPos: [-.05, .36, .42], keyTarget: [0, -.02, -.05], shadowR: 7, floor: .3 });
E.cam.aspect = W / H; E.cam.fov = 26; E.cam.updateProjectionMatrix(); const U = E.U;

// —— background ——
const stops = L.sky.map((c, i) => [[0, .42, .62, .74, 1][i], c]);
E.add(skyPanel({ w: .5, h: .6, z: -.16, gain: 1, stars: spec.stars ?? 80, starMinY: .02, seed, stops }));
if (spec.moon !== false) E.scene.add(moon({ r: .03, x: -.062, y: -.06, z: -.15, gain: 1.5, halo: 5, haloGain: .3, ...(spec.moon || {}) }));
const layers = buildScene(spec.scene || 'city', { sheet, U, L, seed }); layers.forEach(l => { E.add(l.mesh); l.p = l.mesh.position.clone(); });
const desk = buildDesk(spec.desk || 'none', { sheet, U, L }); desk.forEach(l => E.add(l.mesh));

// —— drifting particles; every path closes over 10 s ——
const PT = { snow: ['#ffffff', 90, -1, .0011], embers: [L.glow, 60, 1, .0008], leaves: [L.accent, 34, -1, .0028], dust: ['#ffe9c0', 60, .0, .0006], rain: ['#cfe0f0', 130, -6, .0006] }[spec.particles];
const parts = []; if (PT) { const R = mulberry(seed + 5), [col, n, v, r] = PT; for (let i = 0; i < n; i++) { const k = .6 + R() * .9, g = spec.particles === 'rain' ? new THREE.PlaneGeometry(.0004, .009) : spec.particles === 'leaves' ? new THREE.CircleGeometry(r * k, 3) : new THREE.CircleGeometry(r * k, 10);
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: spec.particles === 'rain' ? .3 : .75, side: THREE.DoubleSide, depthWrite: false })); if (spec.particles === 'embers') m.material.color.multiplyScalar(2.2);
  E.scene.add(m); parts.push({ m, x: (R() - .5) * .24, y: R(), z: -.13 + R() * .08, a: .004 + R() * .01, f: 1 + (R() * 3 | 0), ph: R() * TAU, v: v * (Math.abs(v) > 1 ? 1 : 1 + (R() * 2 | 0)) }); } }

// —— text layout: "!text" banner, "~text" small, plain = headline. Safe area on z=0: x ±.066, y −.09…+.112 ——
const mc = document.createElement('canvas').getContext('2d'), wide = s => { mc.font = `${WT} 100px ${F}`; return mc.measureText(s).width / 100; };
const SLOT = { top: [.074, .078], mid: [.004, .075], low: [-.058, .06], full: [.012, .17], upper: [.045, .13] }, SAFE = .066;
function layout(lines, slot, card) {
  const [cy, mh] = SLOT[slot] || SLOT.top, cap = card ? .021 : .031, wmax = card ? .114 : .128;
  const L0 = lines.map(s => { const k = s[0] === '!' ? 'ban' : s[0] === '~' ? 'small' : 'head', t = k === 'head' ? s : s.slice(1); return { t, k, z: Math.min((k === 'ban' ? wmax - .014 : wmax) / wide(t), cap * (k === 'ban' ? 1.05 : k === 'small' ? .55 : 1)) }; });
  const lh = l => l.z * (l.k === 'ban' ? 1.5 : 1.16); let h = L0.reduce((a, l) => a + lh(l), 0); if (h > mh) { const q = mh / h; L0.forEach(l => { l.z *= q; }); h = mh; }
  let y = h / 2; for (const l of L0) { l.y = y - lh(l) / 2; l.h = lh(l); y -= lh(l); if (l.z < .0105) console.warn(`text too small to read on a phone: "${l.t}": shorten it or split it`); }
  return { L0, h, cy };
}
const dist = (x, s) => { for (const u of s) x.fillRect(u - .0002, 0, .0004, .32); };
const banner = (x, bw, y, h) => { x.fillStyle = L.accent; x.beginPath(); x.moveTo(-bw / 2, y - h * .5); x.lineTo(bw / 2, y - h * .45); x.lineTo(bw / 2 - .004, y); x.lineTo(bw / 2, y + h * .5); x.lineTo(-bw / 2, y + h * .45); x.lineTo(-bw / 2 + .004, y); x.closePath(); x.fill(); };
const inks = (x, l, col) => { if (l.k === 'ban') banner(x, Math.min(.134, wide(l.t) * l.z + .022), l.y, l.h * .94); text(x, l.t, 0, l.y - l.z * .03, l.z, F, { weight: WT, fill: l.k === 'ban' ? ONACC : col }); };
const glowing = (d, k = .42) => ({ draw: d, glowDraw: d, glow: k, glowRes: 1, trans: 0, ppm: 9000 });

function build(it) {
  const g = new THREE.Group(), card = it.kind === 'card', lo = it.lines ? layout(it.lines, it.slot, card) : { cy: (SLOT[it.slot] || SLOT.mid)[0], h: .05, L0: [] }; it.cy = it.y ?? lo.cy; it.h = lo.h; const z = it.z ?? (card ? .003 : .0045), m = [];
  const mk = o => { const s = sheet({ w: .18, h: .66, U, z, ...o }); g.add(s); if (s.material?.userData?.u) E.layers.push(s); m.push(s); return s; }, hung = !it.in || it.in === 'drop' || it.in === 'swing';
  if (it.kind === 'stamp') { const a = lo.L0[0]; a.z = Math.min(.034, .108 / wide(a.t)); const w = wide(a.t) * a.z / 2 + .008, h = a.z * .78;
    mk({ w: .17, h: .1, ...glowing(x => { x.strokeStyle = L.accent; x.fillStyle = L.accent; x.beginPath(); x.roundRect(-w, -h, 2 * w, 2 * h, .003); x.fill(); x.strokeStyle = ONACC; x.lineWidth = .0011; x.beginPath(); x.roundRect(-w + .0028, -h + .0028, 2 * w - .0056, 2 * h - .0056, .002); x.stroke(); text(x, a.t, 0, -a.z * .03, a.z, F, { weight: WT, fill: ONACC }); }, .5), z: .012 }); g.rotation.z = it.rot ?? .14;
  } else if (it.kind === 'strike') { mk({ w: .15, h: .02, ...glowing(x => { x.fillStyle = L.accent; x.beginPath(); x.moveTo(-.066, -.0035); x.lineTo(.067, -.002); x.lineTo(.064, .004); x.lineTo(-.067, .0025); x.fill(); }), z: .011 }); g.rotation.z = it.rot ?? .05;
  } else if (it.kind === 'clip') { it.sprite = true; } else if (it.kind === 'hero') { const f = HEROES[it.hero]; if (!f) console.warn('unknown hero ' + it.hero); else it.upd = f({ g, mk, U, L, text, F, glowing, lib, THREE, it });
  } else if (card) { const pad = .009, hh = lo.h / 2 + pad, face = x => { x.fillStyle = PAPER; x.fillRect(-.067, -hh, .134, hh * 2); lo.L0.forEach(l => inks(x, l, INK)); }, str = x => { if (hung) { x.fillStyle = L.mid; x.save(); x.translate(0, hh - .002); dist(x, [-.05, .05]); x.restore(); } };
    const clipTo = (a, b, f) => x => { x.save(); x.beginPath(); x.rect(-.09, a, .18, b - a); x.clip(); f(x); x.restore(); };
    if (it.cut) { const n = it.cut.after ?? 1, yc = it.cutY = lo.L0[n - 1].y - lo.L0[n - 1].h / 2; const both = f => ({ draw: x => { str(x); f(x); }, glowDraw: f, glow: .4, glowRes: 1, trans: 0, ppm: 8000 });
      it.whole = mk(both(face)); it.top = mk(both(clipTo(yc, .3, face))); it.bot = mk({ ...both(face), draw: clipTo(-.3, yc, face), glowDraw: clipTo(-.3, yc, face) }); }
    else mk({ draw: x => { str(x); face(x); }, glowDraw: face, glow: .4, glowRes: 1, trans: 0, ppm: 8000 }); it.hh = hh;
  } else mk(glowing(x => { if (hung) { x.fillStyle = L.mid; x.save(); x.translate(0, lo.L0[0].y); dist(x, [-.05, .05]); x.restore(); } lo.L0.forEach(l => inks(x, l, CREAM)); }));
  it.g = g; E.scene.add(g); return it;
}
const items = (spec.items || []).map(i => build({ kind: 'sign', slot: 'top', ...i }));
// clips: a grid of transparent frames made by `reel.py asset` from pixelfx, Manim or any PNG sequence
for (const it of items.filter(i => i.sprite)) { const j = await (await fetch(`assets/${it.src}.json`)).json(), t = await new THREE.TextureLoader().loadAsync(`assets/${it.src}.png`); t.colorSpace = THREE.SRGBColorSpace; if (j.pixel) t.magFilter = THREE.NearestFilter; t.repeat.set(1 / j.cols, 1 / j.rows);
  const w = it.w ?? .1, mt = new THREE.Mesh(new THREE.PlaneGeometry(w, w * j.h / j.w), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false })); mt.position.set(it.x || 0, 0, it.z ?? .009); mt.renderOrder = 5; it.g.add(mt);
  it.upd = u => { let f = Math.floor(u * j.fps); f = j.loop ? f % j.n : Math.min(f, j.n - 1); t.offset.set((f % j.cols) / j.cols, 1 - (1 + (f / j.cols | 0)) / j.rows); }; }

// —— scissors, built only when a card is cut ——
const cutter = items.find(i => i.cut); let sc, b1, b2;
if (cutter) { const blade = up => { const s = up ? 1 : -1, f = x => { x.fillStyle = '#c9d3d6'; x.beginPath(); x.moveTo(-.128, 0); x.quadraticCurveTo(-.06, s * .0105, .006, s * .0085); x.lineTo(.012, -s * .007); x.lineTo(0, -s * .003); x.closePath(); x.fill();
  x.strokeStyle = L.accent; x.lineWidth = .0085; x.lineCap = 'round'; x.beginPath(); x.moveTo(.008, 0); x.lineTo(.036, -s * .012); x.stroke(); x.beginPath(); x.ellipse(.057, -s * .021, .023, .0145, -s * .25, 0, TAU); x.stroke(); }; return sheet({ w: .3, h: .12, z: up ? .012 : .0105, U, trans: 0, glow: .16, glowRes: .6, finish: { rim: .8 }, draw: f, glowDraw: f }); };
  sc = new THREE.Group(); b1 = blade(1); b2 = blade(0); sc.add(b1, b2); sc.scale.setScalar(.86); E.scene.add(sc); }
let custom = []; if (spec.custom) { const c = await import('../custom.js'); custom = c.default({ THREE, E, U, L, B, sheet, text, paint, tex, glowing, lib, F, items, spec }) || []; }

// —— motion: `at` is the beat an item LANDS on, so picture and score line up by construction ——
const LEAD = { drop: .4, swing: .45, rise: .4, left: .34, right: .34, pop: .26, unfold: .32, flip: .3, slam: .2, wipe: .22, none: .01 };
const TAIL = { lift: .24, fall: .42, left: .24, right: .24, shrink: .2, flip: .26, fade: .2, none: .01 };
const hits = [...items.filter(i => i.in === 'slam' || i.kind === 'stamp').map(i => i.at * B), ...(cutter ? [cutter.cut.at * B] : [])];
function pose(it, t) {
  const kind = it.in || (it.kind === 'stamp' ? 'slam' : it.kind === 'strike' ? 'wipe' : 'drop'), out = it.out || (it.kind === 'stamp' ? 'shrink' : 'lift'), a = (it.at ?? 0) * B, z = (it.to ?? 16) * B, g = it.g; let T = t;
  if (it.at === undefined && it.to === undefined) T = 1e3;            // no times: on screen for the whole loop
  else if (a < LEAD[kind] && t > DUR - LEAD[kind] + a - .001) T = t - DUR;      // lands on beat 0: enters at the end of the previous loop
  const always = T === 1e3, p = always ? 1 : seg(T, a - LEAD[kind], a), q = always || z >= DUR ? 0 : seg(T, z, z + TAIL[out]);
  g.visible = p > 0 && q < 1; if (!g.visible) return; const r0 = it.kind === 'stamp' ? it.rot ?? .14 : it.kind === 'strike' ? it.rot ?? .05 : 0, w = TAU * t / DUR;
  let x = it.kind === 'hero' ? it.x || 0 : 0, y = it.cy, r = r0 + (it.kind === 'stamp' || it.kind === 'strike' ? 0 : .006 * Math.sin(w * 2 + it.cy * 40)), sx = 1, sy = 1, ry = 0; const e = back(p, 1.3);
  if (kind === 'drop') y += .22 * (1 - e); else if (kind === 'swing') { y += .22 * (1 - eo(p)); const u = T - a; r += .16 * (1 - p) + (u > 0 ? .05 * Math.exp(-u * 3.2) * Math.sin(u * 9) : 0); } else if (kind === 'rise') y -= .26 * (1 - e); else if (kind === 'left') x -= .2 * (1 - e); else if (kind === 'right') x += .2 * (1 - e);
  else if (kind === 'pop') sx = sy = Math.max(.01, back(p, 2.4)); else if (kind === 'unfold') sy = Math.max(.01, back(p, 1.4)); else if (kind === 'flip') ry = -Math.PI / 2 * (1 - eo(p)); else if (kind === 'slam') sx = sy = 1 + 1.5 * (1 - ei(p)); else if (kind === 'wipe') { sx = Math.max(.01, eo(p)); x -= .066 * (1 - sx); }
  if (q > 0) { const k = ei(q); if (out === 'lift') y += .24 * k; else if (out === 'fall') { y -= .3 * k; r += .5 * k; } else if (out === 'left') x -= .22 * k; else if (out === 'right') x += .22 * k; else if (out === 'shrink' || out === 'fade') sx = sy = Math.max(.01, 1 - k); else if (out === 'flip') ry = Math.PI / 2 * k; }
  if (kind === 'slam') g.visible = p > .02; const s = it.scale || 1; g.position.set(x, y, (it.depth || 0) + (kind === 'slam' ? .03 * (1 - ei(p)) : 0)); g.rotation.set(0, ry, r); g.scale.set(sx * s, sy * s, 1); if (it.upd) it.upd(always ? t : Math.max(0, a === 0 ? T + 2 : T - a), t, w);
  if (it.cut) { const c = it.cut.at * B, f = T - c, on = f >= 0; it.whole.visible = !on; it.top.visible = on; it.bot.visible = on; if (on) { const u = Math.max(0, f - .05); it.bot.position.set(-.02 * u, -.0022 * seg(f, 0, .05) - .44 * u * u, .003); it.bot.rotation.z = .34 * Math.sin(Math.min(u * 5, 2.2)); it.bot.visible = f < 1; } }
}
const [ha, hb] = (spec.hush || [99, 99]).map(b => b * B), camZ = track([[0, [.70]], [DUR * .36, [.668]], [DUR * .6, [.645]], [DUR * .78, [.655]], [DUR, [.70]]]);
window.render = t => {
  t = ((t % DUR) + DUR) % DUR; const w = TAU * t / DUR; let kick = 0, flash = 0; for (const h of hits) if (t >= h) { kick += Math.exp(-(t - h) * 10) * Math.sin((t - h) * 62) * .0012; flash += Math.exp(-(t - h) * 7) * .3; }
  const cz = camZ(t)[0]; E.cam.position.set(.012 * Math.sin(w), .002 * Math.sin(w) + kick, cz); E.cam.lookAt(.0015 * Math.sin(w), kick, 0);
  const off = ss(seg(t, ha - .5, ha)) * (1 - ss(seg(t, hb, hb + .5))), fl = 1 + .05 * Math.sin(w * 11) * Math.sin(w * 7);
  layers.forEach((l, i) => { if (l.move) { const d = l.move(w); l.mesh.position.set(l.p.x + d[0], l.p.y + d[1], l.p.z); } if (l.win) l.mesh.material.userData.u.uGlowLit.value = 1.5 * fl * lerp(1, .05, clamp(off * 1.5 - i * .15)); });
  desk.forEach(d => { if (d.flick) d.mesh.material.userData.u.uGlowLit.value = 1 + .12 * Math.sin(w * 23) * Math.sin(w * 13); }); U.uLit.value = lerp(1, .5, off);
  parts.forEach(p => { const y = ((p.y + p.v * t / DUR) % 1 + 1) % 1; p.m.position.set(p.x + p.a * Math.sin(w * p.f + p.ph), -.19 + .38 * y, p.z); { const q = p.m.position, o = p.o ??= p.m.material.opacity; p.m.material.opacity = o * (1 - .85 * ss(seg(q.y, .005, .03)) * (1 - ss(seg(q.y, .115, .135))) * (1 - ss(seg(Math.abs(q.x), .065, .085)))); } p.m.rotation.z = p.ph + (spec.particles === 'leaves' ? w * p.f : 0); if (spec.particles === 'rain') p.m.rotation.z = -.06; });
  items.forEach(i => pose(i, t));
  if (cutter) { const c = cutter.cut.at * B, y = cutter.g.position.y + cutter.cutY; sc.visible = t > c - .9 && t < c + .75; if (sc.visible) { const o = t < c ? lerp(.3, .4, seg(t, c - .4, c - .13)) * (1 - ei(seg(t, c - .13, c))) : .12 * ss(seg(t, c + .2, c + .4)); sc.position.set(t < c ? lerp(.27, .056, eo(seg(t, c - .9, c - .3))) - .022 * ei(seg(t, c - .13, c)) : .034 + .27 * ei(seg(t, c + .18, c + .72)), y, .006); b1.rotation.z = -o * .55; b2.rotation.z = o * .55; } }
  custom.forEach(c => c.update?.(t, w));
  pipe.shot(E.scene, E.cam, { focus: cz - .004, aper: 9, maxCoc: 14, bloom: { strength: .3, radius: .55, threshold: 1.15 } }, pipe.rtA);
  pipe.final({ expo: 1.06 + flash * .25, vig: .28, sat: 1.1, contrast: .12 });
};
window.READY = true;
