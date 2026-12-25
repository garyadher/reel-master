// Hero props: one clear paper object per reel. Each draws around its own origin (about .07 m across) and may return update(secondsSinceLanding, t, w).
import { TAU, back, seg, eo } from './lib.js';
const blob = (x, pts) => { x.beginPath(); pts.forEach((p, i) => i ? (p.length === 2 ? x.lineTo(...p) : x.quadraticCurveTo(...p)) : x.moveTo(...p)); x.closePath(); x.fill(); };
const P = '#f3e3bf', solid = (d, z) => ({ w: .16, h: .16, z, trans: 0, ppm: 9000, draw: d, glowDraw: d, glow: .3, glowRes: 1, finish: { rim: .6 } });
export const HEROES = {
  book({ mk, L, it }) {   // opens on landing, light rises from the gutter
    mk(solid(x => { x.fillStyle = L.accent; blob(x, [[-.054, -.021], [0, -.027, .054, -.021], [.054, .02], [0, .014, -.054, .02]]); }, .004));
    const pg = s => mk(solid(x => { x.fillStyle = P; blob(x, [[0, -.02], [s * .025, -.011, s * .05, -.017], [s * .05, .021], [s * .025, .027, 0, .018]]); x.strokeStyle = 'rgba(70,45,30,.45)'; x.lineWidth = .0007; for (let i = 0; i < 6; i++) { const y = .012 - i * .0048; x.beginPath(); x.moveTo(s * .006, y); x.quadraticCurveTo(s * .025, y + .007, s * .044, y + .002); x.stroke(); } }, .006));
    const a = pg(-1), b = pg(1); return u => { const k = Math.max(.03, back(seg(u, 0, .45), 1.2)); a.scale.x = b.scale.x = k; };
  },
  candle({ mk, L }) {
    mk(solid(x => { x.fillStyle = P; x.beginPath(); x.roundRect(-.009, -.04, .018, .05, .002); x.fill(); x.beginPath(); x.ellipse(-.006, .006, .004, .007, 0, 0, TAU); x.fill(); x.fillStyle = L.accent; x.fillRect(-.024, -.045, .048, .006); x.fillStyle = '#3a2418'; x.fillRect(-.0005, .009, .001, .005); }, .004));
    const f = x => { x.fillStyle = '#ffc765'; blob(x, [[0, .042], [.012, .022, 0, .012], [-.012, .022, 0, .042]]); }, m = mk({ ...solid(f, .006), glow: 2.6 }); return (u, t, w) => { m.scale.set(1 + .05 * Math.sin(w * 19), 1 + .07 * Math.sin(w * 13 + 1), 1); };
  },
  clock({ mk, L }) {   // hands race to twelve
    mk(solid(x => { x.fillStyle = L.accent; x.beginPath(); x.arc(0, 0, .042, 0, TAU); x.fill(); x.fillStyle = P; x.beginPath(); x.arc(0, 0, .037, 0, TAU); x.fill(); x.fillStyle = '#1b1418'; for (let i = 0; i < 12; i++) { x.save(); x.rotate(i * TAU / 12); x.fillRect(-.0008, .029, .0016, i % 3 ? .004 : .007); x.restore(); } }, .004));
    const h = (l, w, z) => mk(solid(x => { x.fillStyle = '#1b1418'; x.beginPath(); x.moveTo(-w, -.005); x.lineTo(0, l); x.lineTo(w, -.005); x.fill(); x.beginPath(); x.arc(0, 0, w * 1.6, 0, TAU); x.fill(); }, z)), a = h(.031, .0014, .007), b = h(.021, .002, .0065); return u => { const k = 1 - eo(seg(u, 0, 1.6)); a.rotation.z = k * TAU * 3; b.rotation.z = k * TAU * .25; };
  },
  raven({ mk, L }) {
    mk(solid(x => { x.fillStyle = L.front; blob(x, [[-.05, -.03], [-.02, -.002, -.004, .022], [.004, .038, .02, .034], [.03, .031, .046, .024], [.034, .021, .027, .02], [.028, -.004, .006, -.022], [-.006, -.026, -.05, -.03]]); x.fillRect(-.002, -.036, .0016, .016); x.fillRect(.006, -.036, .0016, .016); x.fillStyle = L.glow; x.beginPath(); x.arc(.018, .028, .0015, 0, TAU); x.fill(); }, .005));
    const g = mk(solid(x => { x.fillStyle = L.mid; blob(x, [[.006, .012], [-.012, .006, -.044, -.024], [-.012, -.022, .012, -.006]]); }, .0065)); return (u, t, w) => { g.rotation.z = .35 * Math.exp(-u * 2) * Math.sin(u * 22) + .02 * Math.sin(w * 5); };
  },
  ship({ mk, L, g }) {
    mk(solid(x => { x.fillStyle = L.front; blob(x, [[-.046, -.012], [0, -.018, .05, -.008], [.036, -.03], [0, -.034, -.036, -.03]]); for (const [u, h] of [[-.022, .034], [.004, .046], [.028, .032]]) x.fillRect(u - .0006, -.014, .0012, h + .014); x.fillStyle = P; for (const [u, y, w, h] of [[-.022, .003, .02, .024], [.004, .004, .025, .022], [.004, .028, .018, .014], [.028, .003, .018, .022]]) blob(x, [[u - w / 2, y], [u, y + .004, u + w / 2, y], [u + w * .42, y + h], [u, y + h + .004, u - w * .42, y + h]]); }, .004));
    return (u, t, w) => { g.rotation.z += .05 * Math.sin(w * 3); g.position.y += .0025 * Math.sin(w * 3 + 1); };
  },
  bolt({ mk, L, g }) {   // lightning: strikes on landing, then flickers
    const m = mk({ ...solid(x => { x.fillStyle = '#ffe9a8'; blob(x, [[.012, .075], [-.02, .008], [-.003, .01], [-.016, -.05], [.022, .022], [.004, .02], [.03, .075]]); }, .004), glow: 1.6 }); return (u, t, w) => { m.material.emissiveIntensity = 1.3 + .5 * Math.sin(w * 17) * Math.sin(w * 7) + 2 * Math.exp(-u * 6); };
  },
  key({ mk, L }) {
    const m = mk(solid(x => { x.strokeStyle = L.glow; x.fillStyle = L.glow; x.lineWidth = .005; x.beginPath(); x.arc(-.034, 0, .013, 0, TAU); x.stroke(); x.fillRect(-.02, -.0024, .062, .0048); x.fillRect(.026, -.014, .005, .013); x.fillRect(.036, -.011, .005, .01); }, .005)); return u => { m.rotation.z = -.9 * (1 - back(seg(u, 0, .6), 2)); };
  },
};
