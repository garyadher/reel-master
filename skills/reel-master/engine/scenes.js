// Background sets, back to front. Each returns [{mesh, move?:(w)=>[dx,dy], win?:bool}]; w = loop phase 0..2π, so use whole multiples of w only.
import { mulberry, TAU } from './lib.js';
const cut = (x, fn) => { x.save(); x.globalCompositeOperation = 'destination-out'; x.fillStyle = '#000'; fn(); x.restore(); };
const Z = [-.135, -.1, -.062], TR = [.8, .35, .14];
export function buildScene(name, { sheet, U, L, seed }) {
  const out = [], C = L.layers, mk = (i, draw, o = {}) => { const m = sheet({ w: .46, h: .42, z: Z[i], U, trans: TR[i], ppm: 6000, draw, ...o }); out.push({ mesh: m, ...o.meta }); return m; };
  const roofs = (x, R, o) => { let u = -.23; x.fillStyle = o.col; while (u < .23) { const w = o.w * (.7 + R() * .6), y = o.base + o.h * (.6 + R() * .7); x.fillRect(u, -.3, w + .0004, .3 + y);
    x.beginPath(); x.moveTo(u - .001, y); x.lineTo(u + w * .5, y + w * (.25 + R() * .3)); x.lineTo(u + w + .001, y); x.fill(); const cx = u + w * .2, cw = w * .16, ch = w * .55; x.fillRect(cx, y, cw, ch); x.fillRect(cx - cw * .15, y + ch, cw * 1.3, cw * .22); u += w; } };
  const lit = (i, body, cells, ww, wh, arch = 1) => { const pane = (x, a, b) => { x.beginPath(); x.roundRect(a, b, ww, wh, arch ? [0, 0, ww * .45, ww * .45] : 0); x.fill(); };
    mk(i, x => { body(x); x.fillStyle = L.glow; cells.forEach(c => pane(x, c[0], c[1])); x.fillStyle = C[i]; cells.forEach(([a, b]) => { x.fillRect(a + ww * .46, b, ww * .08, wh); x.fillRect(a, b + wh * .46, ww, wh * .05); }); },
      { glow: 1, glowRes: 1, glowDraw: x => { x.fillStyle = L.glow; cells.forEach(c => { x.globalAlpha = .5 + c[2] * .5; pane(x, c[0], c[1]); }); }, meta: { win: true } }); };
  const grid = (R, x0, x1, top, rows, dx, dy, p) => { const c = []; for (let u = x0; u < x1; u += dx) for (let r = 0; r < rows; r++) if (R() < p) c.push([u, top - r * dy, R()]); return c; };
  const ridge = (x, col, base, amp, s, sharp) => { const R = mulberry(s), n = 34, ph = [R() * 9, R() * 9, R() * 9]; x.fillStyle = col; x.beginPath(); x.moveTo(-.24, -.25);
    for (let i = 0; i <= n; i++) { const u = -.24 + .48 * i / n, y = base + amp * (.55 * Math.sin(u * 17 + ph[0]) + .3 * Math.sin(u * 41 + ph[1])) + (sharp ? amp * .7 * (R() - .5) : 0); x.lineTo(u, y); } x.lineTo(.24, -.25); x.fill(); };
  const fir = (x, u, y, h) => { x.beginPath(); for (let k = 0; k < 4; k++) { const a = y + h * (.14 + k * .2), w = h * (.27 - k * .055); x.moveTo(u - w, a); x.lineTo(u, a + h * .36); x.lineTo(u + w, a); } x.fill(); x.fillRect(u - h * .02, y - .1, h * .04, .1 + h * .3); };
  const R = mulberry(seed + 11), S = {
    city() {
      mk(0, x => { roofs(x, mulberry(seed + 4), { col: C[0], w: .02, h: .02, base: -.075 }); x.beginPath(); x.ellipse(.005, -.05, .018, .021, 0, 0, Math.PI); x.fill(); x.fillRect(-.013, -.09, .036, .041); x.fillRect(.0035, -.03, .003, .012);
        x.fillRect(.066, -.12, .014, .1); x.beginPath(); x.moveTo(.0645, -.02); x.lineTo(.073, .008); x.lineTo(.0815, -.02); x.fill(); cut(x, () => { x.beginPath(); x.arc(.073, -.029, .005, 0, TAU); x.fill(); }); });
      lit(1, x => roofs(x, mulberry(seed + 12), { col: C[1], w: .034, h: .026, base: -.1 }), grid(R, -.21, .21, -.1, 6, .0115, .016, .42), .0048, .0085);
      lit(2, x => roofs(x, mulberry(seed + 31), { col: C[2], w: .055, h: .022, base: -.128 }), grid(R, -.21, .21, -.128, 4, .0165, .024, .5), .0072, .0128);
    },
    forest() {
      mk(0, x => { ridge(x, C[0], -.07, .012, seed, 0); for (let i = 0; i < 46; i++) fir(x, -.23 + i * .0102, -.075 + R() * .008, .03 + R() * .02); });
      mk(1, x => { x.fillStyle = C[1]; x.fillRect(-.23, -.3, .46, .19); for (let i = 0; i < 24; i++) fir(x, -.23 + i * .02 + R() * .008, -.112 + R() * .008, .055 + R() * .035); });
      mk(2, x => { x.fillStyle = C[2]; x.fillRect(-.23, -.3, .46, .165); for (const u of [-.112, -.082, .08, .108]) fir(x, u, -.14, .15 + R() * .05); for (let i = 0; i < 9; i++) fir(x, -.05 + i * .0125, -.14, .02 + R() * .012); });
    },
    mountains() { mk(0, x => ridge(x, C[0], -.035, .04, seed + 1, 1)); mk(1, x => ridge(x, C[1], -.085, .03, seed + 2, 1)); mk(2, x => { ridge(x, C[2], -.125, .012, seed + 3, 0); for (let i = 0; i < 22; i++) fir(x, -.22 + i * .02, -.132 + R() * .006, .02 + R() * .016); }); },
    sea() {
      const wave = (x, col, base, a, n) => { x.fillStyle = col; x.beginPath(); x.moveTo(-.24, -.25); for (let i = 0; i < n; i++) { const u = -.24 + .48 * i / n, d = .48 / n; x.lineTo(u, base); x.quadraticCurveTo(u + d * .62, base + a * .2, u + d * .72, base + a); x.quadraticCurveTo(u + d * .78, base + a * .1, u + d, base); } x.lineTo(.24, -.25); x.fill(); };
      mk(0, x => { wave(x, C[0], -.075, .006, 26); }, { meta: { move: w => [.004 * Math.sin(w), .0012 * Math.sin(2 * w)] } });
      mk(1, x => wave(x, C[1], -.1, .013, 13), { meta: { move: w => [-.007 * Math.sin(w), .002 * Math.sin(2 * w + 1)] } });
      mk(2, x => wave(x, C[2], -.13, .022, 8), { meta: { move: w => [.01 * Math.sin(w + 1), .003 * Math.sin(2 * w + 2)] } });
    },
    manor() {
      mk(0, x => ridge(x, C[0], -.075, .016, seed, 0));
      const body = x => { x.fillStyle = C[1]; ridge(x, C[1], -.112, .008, seed + 5, 0); x.fillRect(-.06, -.2, .12, .135); for (const [u, w, h] of [[-.074, .024, .115], [.05, .024, .1], [-.012, .024, .095]]) { x.fillRect(u, -.16, w, h + .02); x.beginPath(); x.moveTo(u - .003, -.14 + h); x.lineTo(u + w / 2, -.14 + h + w * 1.5); x.lineTo(u + w + .003, -.14 + h); x.fill(); }
        for (const u of [-.04, .03]) x.fillRect(u, -.07, .006, .02); x.beginPath(); x.moveTo(-.064, -.066); x.lineTo(-.03, -.05); x.lineTo(.03, -.05); x.lineTo(.064, -.066); x.fill(); };
      lit(1, body, [[-.066, -.05, 1], [.058, -.062, .8], [-.004, -.066, 1], [-.045, -.088, .7], [-.03, -.088, .9], [.022, -.088, 1], [.038, -.088, .6]], .0068, .012);
      mk(2, x => { ridge(x, C[2], -.137, .007, seed + 6, 0); x.lineWidth = .0016; x.strokeStyle = C[2]; for (let i = 0; i < 30; i++) { const u = -.15 + i * .0103; x.beginPath(); x.moveTo(u, -.2); x.lineTo(u, -.112); x.stroke(); x.beginPath(); x.moveTo(u - .0016, -.113); x.lineTo(u, -.106); x.lineTo(u + .0016, -.113); x.fill(); } x.fillRect(-.16, -.12, .32, .0016);
        const tree = (u, y, l, a, d) => { if (!d) return; const e = [u + Math.cos(a) * l, y + Math.sin(a) * l]; x.lineWidth = d * d * .00032; x.beginPath(); x.moveTo(u, y); x.lineTo(...e); x.stroke(); tree(...e, l * .74, a + .32 + R() * .25, d - 1); tree(...e, l * .74, a - .32 - R() * .25, d - 1); }; x.lineCap = 'round'; tree(-.093, -.15, .045, 1.5, 6); });
    },
    library() {
      const shelves = (i, dx, rows, y0, dy, bw) => { const M = L.accent, cols = [C[Math.max(0, i - 1)], C[i], L.mid, M, L.front]; mk(i, x => { x.fillStyle = C[i]; for (const s of [-1, 1]) x.fillRect(s > 0 ? dx : -.23, -.21, .23 - dx, .42); for (let r = 0; r < rows; r++) { const y = y0 + r * dy;
        for (const s of [-1, 1]) { const a = s > 0 ? dx + .004 : -.23, b = s > 0 ? .23 : -dx - .004; x.fillStyle = L.front; x.fillRect(a, y, b - a, dy * .86); let u = a + .001; while (u < b - bw) { const w = bw * (.6 + R() * .8), h = dy * (.5 + R() * .3); x.fillStyle = cols[(R() * cols.length) | 0]; x.fillRect(u, y, w, h); x.fillStyle = L.glow; x.globalAlpha = .35; x.fillRect(u, y + h * .75, w, h * .05); x.globalAlpha = 1; u += w + bw * .06; } } } }); };
      mk(0, x => { x.fillStyle = C[1]; x.fillRect(-.23, -.21, .46, .42); cut(x, () => { x.beginPath(); x.roundRect(-.045, -.12, .09, .135, [0, 0, .045, .045]); x.fill(); }); x.fillStyle = C[1]; x.fillRect(-.001, -.12, .002, .14); for (let k = 0; k < 3; k++) x.fillRect(-.045, -.09 + k * .035, .09, .002); }, { trans: .3 });
      shelves(1, .068, 9, -.19, .045, .007); shelves(2, .09, 7, -.2, .058, .01);
    },
  };
  (S[name] || S.city)(); if (!S[name]) console.warn('unknown scene ' + name); return out;
}
// Foreground props in a strip under the text (bottom 20% is covered by Instagram's own UI, so keep these decorative)
export function buildDesk(name, { sheet, U, L }) {
  const o = [], M = L.mid, F = L.front, base = { w: .26, h: .14, x: 0, y: -.15, z: -.008, U, trans: .03, finish: { rim: .75, rimPx: 4 } };
  const table = x => { x.fillStyle = F; x.fillRect(-.13, -.07, .26, .072); }, bk = (x, a, b, w, h, c) => { x.fillStyle = c; x.beginPath(); x.roundRect(a, b, w, h, .001); x.fill(); };
  const candle = (x, u, h) => { x.fillStyle = '#e9d7b0'; x.beginPath(); x.roundRect(u - .005, .002, .01, h, .001); x.fill(); x.fillStyle = M; x.fillRect(u - .011, .001, .022, .003); }, flame = (x, u, y) => { x.beginPath(); x.moveTo(u, y + .017); x.quadraticCurveTo(u + .006, y + .005, u, y); x.quadraticCurveTo(u - .006, y + .005, u, y + .017); x.fill(); };
  const books = (x, u) => { bk(x, u, .002, .05, .007, M); bk(x, u + .003, .009, .046, .006, L.accent); bk(x, u - .001, .015, .049, .0065, L.layers[2]); };
  const D = { none() {}, books: x => { table(x); books(x, -.07); bk(x, .03, .002, .042, .008, M); }, candle: x => { table(x); books(x, .02); candle(x, -.05, .034); x.fillStyle = L.glow; flame(x, -.05, .038); },
    quill: x => { table(x); bk(x, -.075, .002, .06, .003, '#e9d7b0'); x.fillStyle = M; x.beginPath(); x.roundRect(.03, .002, .02, .015, .003); x.fill(); x.fillRect(.035, .016, .01, .004); x.fillStyle = '#e9d7b0'; x.beginPath(); x.moveTo(.04, .018); x.quadraticCurveTo(.05, .05, .072, .066); x.quadraticCurveTo(.07, .04, .04, .018); x.fill(); } };
  if (D[name] && name !== 'none') { const c = name === 'candle'; o.push({ mesh: sheet({ ...base, draw: D[name], ...(c ? { glow: 2.4, glowRes: 1, glowDraw: x => { x.fillStyle = L.glow; flame(x, -.05, .038); } } : {}) }), flick: c }); } return o;
}
