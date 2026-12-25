#!/usr/bin/env python3
"""reel.py new <dir> [--from example] | draft <dir> | build <dir> [--no-voice] | asset <dir> <name> pixelfx <category/effect> | asset <dir> <name> frames <folder|video> [--fps 30]
draft: checks the script, makes the voice, writes ONE contact sheet (out/draft.jpg). build: full 1440x2560 film + poster + quality report."""
import json, os, sys, shutil, subprocess as sp, glob, time, re, math
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LIB = os.environ.get('LIB') or os.path.expanduser('~/lemo-opuscar'); PY = LIB + '/.venv/bin/python'
CFG = os.path.expanduser('~/.config/reel-master-librosa'); B = 60 / 96; SLAM = lambda i: i.get('in') == 'slam' or i.get('kind') == 'stamp'; t0 = time.time()
env = {**os.environ, 'LIB': LIB, 'LEMO_COLOR': 'bt709'}
def run(c, **k):
    r = sp.run(c, cwd=k.pop('cwd', LIB), env=env, capture_output=True, text=True, **k)
    if r.returncode: sys.exit(f"FAILED: {' '.join(map(str, c))[:160]}\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout + r.stderr
def load(d): return json.load(open(d + '/reel.json'))
def words(it): return ' '.join(s.lstrip('!~') for s in it.get('lines', []))
def lint(S):
    bad, items = [], S['items']; plain = [i for i in items if i.get('lines') and i.get('kind') != 'stamp']
    for i in plain:
        a, z = i.get('at', 0), i.get('to', 16); need = len(words(i).replace(' ', '')) / 20 + .4
        if (z - a) * B < need - .1: bad.append(f'"{words(i)}" is up for {(z - a) * B:.1f}s but takes {need:.1f}s to read: hold it longer or cut words')
    h = sorted([i['at'] for i in items if SLAM(i)] + [i['cut']['at'] for i in items if i.get('cut')])
    if len(h) > 3: bad.append(f'{len(h)} big impacts; keep 3 at most or none of them lands')
    for i in items:
        for k in ('at', 'to'):
            if i.get(k) is not None and not 0 <= i[k] <= 16: bad.append(f'{k}={i[k]} is outside beats 0-16')
    for n, a in enumerate(plain):
        for b in plain[n + 1:]:
            sa, sb = a.get('slot', 'top'), b.get('slot', 'top'); zone = {'top': {1}, 'mid': {2}, 'low': {3}, 'upper': {1, 2}, 'full': {1, 2, 3}}
            if zone[sa] & zone[sb] and max(a.get('at', 0), b.get('at', 0)) < min(a.get('to', 16), b.get('to', 16)): bad.append(f'"{words(a)}" and "{words(b)}" share the {sa}/{sb} area at the same time')
    first = [i for i in items if i.get('lines') and i.get('at', 0) == 0]
    if not first: bad.append('nothing readable on beat 0: the first frame must carry the hook')
    if any(i.get('to', 16) == 16 and i.get('at') not in (None, 0) and i.get('lines') for i in items): bad.append('an item stays up to beat 16 and would pop off at the loop: end it by beat 15.3')
    c = S.get('caption', ''); tags = re.findall(r'#\w+', c)
    if c and '?' not in c: bad.append('caption has no question')
    if c and not 10 <= len(tags) <= 14: bad.append(f'caption has {len(tags)} hashtags, use 10-14')
    return bad
def voice(d, S):
    L = [(f'v{n}', i) for n, i in enumerate(S['items']) if i.get('say')]; os.makedirs(d + '/voices', exist_ok=True); at = {}
    if not L: return at
    v = S.get('voice', {}); start = [i.get('say_at', i.get('at', 0) + .2) * B for _, i in L]; end = start[1:] + [9.8]; speed = [v.get('speed', 1.1)] * len(L); key = json.dumps([[i['say'] for _, i in L], v, start]); kf = d + '/voices/key'
    if os.path.exists(kf) and open(kf).read() == key: return json.load(open(d + '/voices/at.json'))
    for _ in range(2):
        json.dump([{'id': k, 'text': i['say'], 'voice': v.get('id', 'bm_george'), 'speed': round(s, 3)} for (k, i), s in zip(L, speed)], open(d + '/voices/lines.json', 'w')); run([PY, 'core/tts/tts.py', d + '/voices/lines.json', d + '/voices']); D = json.load(open(d + '/voices/dur.json'))
        over = [(D[k], e - s - .08) for (k, _), s, e in zip(L, start, end)]
        if all(a <= b for a, b in over): break
        speed = [min(1.3, s * max(1, a / b * 1.02)) for s, (a, b) in zip(speed, over)]
    late = [f'"{i["say"]}" runs {a - b:.1f}s past its slot' for (k, i), (a, b) in zip(L, over) if a > b + .05]
    if late: sys.exit('VOICE TOO LONG, shorten: ' + '; '.join(late))
    at = {k: s for (k, _), s in zip(L, start)}; json.dump(at, open(d + '/voices/at.json', 'w')); open(kf, 'w').write(key); return at
def new(d, ex):
    if os.path.exists(d + '/reel.json'): sys.exit(d + ' already has a reel.json')
    os.makedirs(d, exist_ok=True); sync(d); S = json.load(open(f'{K}/examples/{ex}.json')); S['slug'] = os.path.basename(d); json.dump(S, open(d + '/reel.json', 'w'), indent=1, ensure_ascii=False); print('edit', d + '/reel.json')
def sync(d):
    shutil.copytree(K + '/engine', d + '/engine', dirs_exist_ok=True, ignore=shutil.ignore_patterns('index.html')); shutil.copy(K + '/engine/index.html', d + '/index.html'); shutil.copy(K + '/CREDITS', d + '/CREDITS'); os.makedirs(d + '/out', exist_ok=True)
def keytimes(S):
    ts = {0.0, 9.95}
    for i in S['items']:
        if i.get('at') is None or not i.get('lines'): continue
        a, z = i['at'] * B, i.get('to', 16) * B; ts.add(round(a + min(.35, (z - a) / 2), 2) if SLAM(i) else round((a + z) / 2, 2))
        if i.get('cut'): c = i['cut']['at'] * B; ts |= {round(c - .2, 2), round(c + .25, 2)}
    out = []
    for t in sorted(ts):
        if not out or t - out[-1] > .22: out.append(t)
    return [str(t) for t in out]
def draft(d, quiet=0):
    sync(d); S = load(d); bad = lint(S); print('\n'.join('CHECK: ' + b for b in bad) or 'script checks: ok'); vp = voice(d, S); shutil.rmtree(d + '/stills', ignore_errors=True); T = keytimes(S)
    o = run(['node', 'core/render/still.mjs', d, *T, '--size', '720x1280']); w = [l for l in o.splitlines() if 'too small' in l or 'unknown' in l or 'rror' in l]; print('\n'.join(w))
    run([PY, 'core/render/sheet.py', d + '/out/draft.jpg', *[f'{d}/stills/t_{t}.jpg' for t in T], '--cols', '5', '--w', '300']); print(f'{d}/out/draft.jpg  ({len(T)} frames)  {time.time() - t0:.0f}s'); return bad
def build(d, novoice):
    sync(d); S = load(d); bad = lint(S)
    if bad: print('\n'.join('CHECK: ' + b for b in bad))
    if not novoice: voice(d, S)
    r = sp.Popen(['node', 'core/render/video.mjs', d, '--fps', '30', '--workers', '6', '--size', '1440x2560', '--out', d + '/out/video.mp4'], cwd=LIB, env=env, stdout=sp.PIPE, stderr=sp.STDOUT, text=True)
    run([PY, K + '/scripts/score.py', d]); o = r.communicate()[0]
    if r.returncode: sys.exit('RENDER FAILED\n' + o[-1500:])
    f = f"{d}/{S['slug']}{'-music-only' if novoice else ''}.mp4"; mux = run(['sh', 'core/render/mux.sh', d + '/out/video.mp4', d + f"/out/mix{'_novoice' if novoice else ''}.wav", f, '30', '0']); run(['ffmpeg', '-v', 'error', '-y', '-ss', str(S.get('cover', 1)), '-i', f, '-frames:v', '1', '-q:v', '2', d + '/poster.jpg']); report(d, S, f, mux, novoice); print(f'total {time.time() - t0:.0f}s')
def report(d, S, f, mux, novoice):
    p = json.loads(run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,nb_read_packets,r_frame_rate:format=duration,size', '-of', 'json', f])); v = p['streams'][0]; num = lambda k: float(re.search(k + r':\s+(-?[\d.]+)', mux).group(1)); I, PK = num('I'), num('Peak'); R = []
    R.append((v['width'] == 1440 and v['height'] == 2560 and v['nb_read_packets'] == '300', f"picture {v['width']}x{v['height']}, {v['nb_read_packets']} frames, {float(p['format']['duration']):.2f}s, {int(p['format']['size']) / 1e6:.1f} MB"))
    R.append((abs(I + 14) <= 1 and PK <= -1, f'loudness {I} LUFS, peak {PK} dB'))
    b = run(['ffmpeg', '-hide_banner', '-i', f, '-vf', 'blackdetect=d=0.03:pix_th=0.06', '-an', '-f', 'null', '-']); R.append(('black_start' not in b, 'no black frames'))
    q = run([PY, '-c', f'''
import subprocess,numpy as np
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",{(d + "/out/video.mp4")!r},"-vf","scale=90:160,format=gray","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,160,90).astype(float)
g=np.abs(np.diff(x,axis=0)).mean((1,2)); print(np.abs(x[0]-x[-1]).mean(), max(g[-3:].max(),g[:3].max()))''']).split(); R.append((float(q[0]) <= max(2.5, float(q[1]) * 1.2), f'loop seam {float(q[0]):.2f} (frames beside it change up to {float(q[1]):.2f})'))
    ml = os.environ.get('LIBROSA_PY') or (open(CFG).read().strip() if os.path.exists(CFG) else PY); hits = json.load(open(d + '/out/hits.json'))
    if hits and sp.run([ml, '-c', 'import librosa'], capture_output=True).returncode == 0:
        o = run([ml, '-c', f'import librosa,json\ny,s=librosa.load({(d + "/out/fx.wav")!r},sr=None)\no=librosa.onset.onset_detect(y=y,sr=s,units="time",hop_length=256)\nprint(json.dumps([float(min(abs(o-h))) for h in {hits}]))']).strip().splitlines()[-1]; m = max(json.loads(o)); R.append((m < .05, f'impacts on the beat: worst {m * 1000:.0f} ms (librosa)'))
    if not novoice and os.path.exists(d + '/voices/at.json'):
        a = sp.run([PY, 'core/tts/asr_check.py', d + '/voices/lines.json', d + '/voices'], cwd=LIB, env=env, capture_output=True, text=True); R.append((a.returncode == 0, 'narration understood word for word' if a.returncode == 0 else 'narration check: ' + ' | '.join(l for l in (a.stdout + a.stderr).splitlines() if not l.startswith('OK'))[-300:]))
    print('\n'.join(('PASS ' if ok else 'FAIL ') + s for ok, s in R)); print(f)
def asset(d, name, kind, src, fps):
    os.makedirs(d + '/assets', exist_ok=True); out = f'{d}/assets/{name}'
    if kind == 'pixelfx':
        X = sorted(glob.glob(os.path.expanduser('~/.claude/plugins/cache/pixelfx/pixelfx/*')))[-1]
        o = run(['node', '--input-type=module', '-e', f'''import {{loadEffect,renderFrames,spriteSheet}} from {json.dumps(X + "/tools/lib/fxlib.mjs")}; import fs from "fs"; const fx=await loadEffect({json.dumps(src)}), r=renderFrames(fx,{{bg:"none"}}), s=spriteSheet(fx,r,"a"), c=s.json.meta.pixelfx.columns; fs.writeFileSync({json.dumps(out + ".png")},s.png); fs.writeFileSync({json.dumps(out + ".json")},JSON.stringify({{w:fx.meta.size[0]??fx.meta.size.w,h:fx.meta.size[1]??fx.meta.size.h,cols:c,rows:Math.ceil(r.n/c),n:r.n,fps:r.fps,loop:!!fx.meta.loop,pixel:true}}))''']); print(out + '.png'); return
    tmp = d + '/out/_frames'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    if os.path.isdir(src): fs = sorted(glob.glob(src + '/*.png'))
    else: run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps={fps}', '-pix_fmt', 'rgba', tmp + '/%04d.png']); fs = sorted(glob.glob(tmp + '/*.png'))
    if not fs: sys.exit('no frames in ' + src)
    run([PY, '-c', f'''
import json,math
from PIL import Image
fs={fs!r}; im=[Image.open(f).convert("RGBA") for f in fs]; w,h=im[0].size; c=math.ceil(math.sqrt(len(im)*h/w)); r=math.ceil(len(im)/c); k=min(1,8192/(c*w),8192/(r*h)); w,h=int(w*k),int(h*k)
S=Image.new("RGBA",(c*w,r*h))
for i,m in enumerate(im): S.paste(m.resize((w,h)),(i%c*w,i//c*h))
S.save({(out + ".png")!r}); json.dump(dict(w=w,h=h,cols=c,rows=r,n=len(im),fps={fps},loop=False),open({(out + ".json")!r},"w"))''']); shutil.rmtree(tmp, ignore_errors=True); print(out + '.png', len(fs), 'frames')
if __name__ == '__main__':
    a = sys.argv[1:]; o = lambda k, v=None: a[a.index(k) + 1] if k in a else v
    if len(a) < 2: sys.exit(__doc__)
    d = os.path.abspath(os.path.expanduser(a[1])); c = a[0]
    if c == 'new': new(d, o('--from', 'myth'))
    elif c == 'draft': draft(d)
    elif c == 'build': build(d, '--no-voice' in a)
    elif c == 'asset' and len(a) >= 5: asset(d, a[2], a[3], a[4], int(o('--fps', 30)))
    else: sys.exit(__doc__)
