"""Original score + effects + voice for one 10 s loop at 96 bpm, all derived from reel.json. Usage: score.py <project>
Everything is synthesised here, so there is no music to license. Writes out/mix.wav, out/mix_novoice.wav and out/fx.wav (for the sync check)."""
import os, sys, json, numpy as np, soundfile as sf, soxr
sys.path.insert(0, os.environ['LIB'] + '/core/audio'); import sfx; from sfx import *
H = sys.argv[1]; S = json.load(open(H + '/reel.json')); SR = sfx.SR; N = 10 * SR; B = 60 / 96
rg = np.random.default_rng(sum(map(ord, S['slug'])) * 7919)
bus = lambda: np.zeros((N * 2, 2)); f = lambda m: 440 * 2 ** ((m - 69) / 12)
def put(b, x, at, g=1., pan=0.):
    i = int(round((at % 10) * SR)); x = np.asarray(x); l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4); e = min(len(x), len(b) - i); b[i:i + e, 0] += x[:e] * g * l * 1.414; b[i:i + e, 1] += x[:e] * g * r * 1.414
wrap = lambda b: b[:N] + b[N:2 * N]                      # tails run into the start of the loop
T = lambda d: np.arange(int(d * SR)) / SR
def box(m, d=1.6): t = T(d); w = f(m) * 2 * np.pi; return (np.sin(w * t) * np.exp(-t / .5) + .35 * np.sin(w * 3.01 * t) * np.exp(-t / .16) + .14 * np.sin(w * 6.2 * t) * np.exp(-t / .05)) * np.minimum(1, t / .002)
def pluck(m, d=1.1):
    p = int(SR / f(m)); b = lp(np.random.default_rng(m).uniform(-1, 1, p * 4), 2200)[:p]; b -= b.mean(); o = np.zeros(int(d * SR))
    for i in range(len(o)): o[i] = b[i % p]; b[i % p] = .4975 * (b[i % p] + b[(i + 1) % p])
    return norm(o) * np.minimum(1, np.arange(len(o)) / 60)
def pad(ms, d): t = T(d); e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5); return lp(sum(np.sin(2 * np.pi * f(m) * t + k) + .4 * np.sin(2 * np.pi * f(m) * 2.008 * t) for k, m in enumerate(ms)), 1400) * e
kick = lambda: norm(thump(1, 52))
# mood: root, four chords (semitones from root, one per 4 beats), scale, lead, density, pad level, drums
M = {'sly': (62, [(0, 3, 7), (0, 3, 8), (5, 8, 12), (7, 11, 14)], (0, 2, 3, 5, 7, 8, 11), box, .85, .028, 0), 'wonder': (60, [(0, 4, 7), (9, 12, 16), (5, 9, 12), (7, 11, 14)], (0, 2, 4, 7, 9), box, .8, .04, 0),
     'dread': (57, [(0, 3, 7), (1, 5, 8), (0, 3, 7), (-1, 2, 5)], (0, 1, 3, 5, 7, 8), box, .35, .07, 1), 'adventure': (62, [(0, 3, 7), (-4, 0, 3), (3, 7, 10), (-2, 2, 5)], (0, 2, 3, 5, 7, 8, 10), pluck, 1., .03, 2), 'tender': (65, [(0, 4, 7), (-3, 0, 4), (-7, -3, 0), (-5, -1, 2)], (0, 2, 4, 7, 9), pluck, .55, .05, 0)}
root, CH, SC, lead, dens, plev, drums = M[S.get('mood', 'sly')]; mus = bus(); ha, hb = S.get('hush', [99, 99]); hush = lambda b: ha <= b < hb
last = root + 12
for c, ch in enumerate(CH):
    b0 = c * 4; put(mus, pad([root + n for n in ch], 2.9), b0 * B, plev)
    for k in range(4):
        if not hush(b0 + k): put(mus, pluck(root - 24 + (ch[0] if k % 2 == 0 else ch[2] if ch[2] < 12 else ch[1])), (b0 + k) * B, .5 if k % 2 == 0 else .34, -.1)
    for k in range(8):                                   # lead: chord tones on beats, nearest scale steps between them
        b = b0 + k / 2
        if hush(b) or rg.random() > dens * (1 if k % 2 == 0 else .75): continue
        pool = [root + 12 + n + o for o in (0, 12) for n in (ch if k % 2 == 0 else SC)]; pool = [p for p in pool if root + 7 <= p <= root + 26 and p != last]; last = min(pool, key=lambda p: abs(p - last) + rg.random() * 5)
        put(mus, lead(last), b * B, .17, .18); put(mus, lp(lead(last), 2500), b * B + .28, .045, -.5)
for k in range(32):
    b = k / 2
    if hush(b): continue
    if drums == 0: put(mus, hp(click(1.2 if k % 2 else 1., .6), 2500), b * B, .05 if k % 2 else .08, .3)
    if drums == 1 and k % 8 in (0, 1): put(mus, kick(), b * B, .4 if k % 8 == 0 else .25)
    if drums == 2: put(mus, kick() if k % 4 == 0 else hp(noise(.05), 5000) * np.hanning(int(round(.05 * SR))), b * B, .42 if k % 4 == 0 else .035)
fx = bus(); paper = lambda d=.3: norm(bp(noise(d), 1200, 7000) * np.hanning(int(round(d * SR)))); hits = []
for it in S['items']:
    a, k = it.get('at'), it.get('in') or {'stamp': 'slam', 'strike': 'wipe'}.get(it.get('kind'), 'drop')
    if a is not None:
        if k == 'slam': put(fx, whoosh(.25), a * B - .25, .1); put(fx, norm(thump(1, 62)), a * B, .6); put(fx, norm(click(.6)), a * B, .14); hits.append(a * B)
        elif k == 'pop': put(fx, norm(pop()), a * B, .22)
        else: put(fx, paper(.32), a * B - .3, .1, -.2); put(fx, norm(clack(1.1)), a * B, .08)
        if it.get('chime') or it.get('kind') == 'hero':
            for j, n in enumerate(CH[int(a // 4) % 4]): put(fx, box(root + 12 + n, 2), a * B + j * .05, .09, .3 - j * .2)
    if it.get('to') is not None and it['to'] < 16: put(fx, paper(.26), it['to'] * B, .06, .2)
    if it.get('cut'):
        c = it['cut']['at'] * B; t = T(.5); ring = norm(sum(np.sin(2 * np.pi * q * t) * np.exp(-t / d) for q, d in ((3150, .09), (5230, .06), (7410, .04)))) * .45; n = norm(hp(noise(.09), 2500) * np.exp(-np.arange(int(round(.09 * SR))) / SR / .018)); ring[:len(n)] += n; put(fx, ring, c, .42, .1); put(fx, paper(.5), c + .13, .1, -.3); hits.append(c)
vo = bus(); lines = json.load(open(H + '/voices/at.json')) if os.path.exists(H + '/voices/at.json') else {}
for i, at in lines.items(): x, sr = sf.read(f'{H}/voices/{i}.wav'); x = soxr.resample(x, sr, SR); put(vo, norm(compress(hp(x, 90), .2, 3.5), .62), at)
m, x, v = wrap(mus), wrap(fx), wrap(vo); duck = 1 - .45 * np.clip(lp(np.abs(v).max(1), 6) / .12, 0, 1)
m = m * (.09 / max(1e-6, np.sqrt((m ** 2).mean())))      # same music level whatever the mood
def out(n, y): sf.write(f'{H}/out/{n}.wav', np.clip(y / max(1, np.abs(y).max() / .92), -1, 1), SR)
out('mix', m * duck[:, None] * .42 + x * .75 + v * 1.15); out('mix_novoice', m * 1.2 + x); sf.write(f'{H}/out/fx.wav', x, SR); json.dump(sorted(hits), open(H + '/out/hits.json', 'w'))
