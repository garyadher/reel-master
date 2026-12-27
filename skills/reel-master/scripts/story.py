#!/usr/bin/env python3
"""story.py new|draft|look|build <project> ...
new    copy the kit and an example script into a new folder
voice  record the voice only
draft  voice + timing + a contact sheet (out/draft.jpg) and CHECK lines. --keep-voice skips re-recording
look   stills at given seconds: look <project> 3.2 5.1  -> out/look.jpg
check  re-run the checks on a finished mp4 without rendering
build  voice, score, 1440x2560 render, mux, checks -> <project>/<slug>.mp4
photo  picture post from "slides" in story.json -> <slug>.mp4 (silent reel, ready for an Instagram track) + slides/1.jpg.. (4:5 carousel).
       --draft makes only out/draft.jpg. See references/picture-posts.md
new takes --photo for the picture-post example, --quiz for the timed quiz"""
import json,os,re,shutil,subprocess as sp,sys,concurrent.futures as cf
from pathlib import Path
HERE=Path(__file__).resolve().parent;STUDIO=(HERE/'kit.js').exists();KIT=HERE if STUDIO else HERE.parent/'story';LIB=os.environ.get('LIB',os.path.expanduser('~/lemo-opuscar'));os.environ['LIB']=LIB;PY=LIB+'/.venv/bin/python'
def run(*c,cwd=LIB,ok=True):
    r=sp.run([str(q) for q in c],cwd=cwd,capture_output=True,text=True)
    if ok and r.returncode:sys.exit(f'FAILED {c[1] if len(c)>1 else c[0]}\n{(r.stderr or r.stdout)[-1500:]}')
    return r.stdout+r.stderr
def read_whole(D):
    """quiz: the narrator reads every question in full, exactly as it is shown"""
    p=D/'story.json';J=json.load(open(p));ch=False
    for l in J.get('lines',[]):
        if l.get('ask') and l.get('say')!=' '.join(l['ask']):l['say']=' '.join(l['ask']);ch=True
    own=lambda l:str(l.get('voice',J.get('voice',''))).startswith('service:')   # your own voice: natural pace, no built-in speed-up
    for l in J.get('lines',[]):
        if own(l) and 'speed' not in l:l['speed']=1.0;ch=True
    if str(J.get('voice','')).startswith('service:') and 'one_voice' not in J:J['one_voice']=True;ch=True
    if ch:json.dump(J,open(p,'w'),indent=1,ensure_ascii=False)
def record(D):
    """voice; a quiz that runs over 30 s is read a little faster, never cut short"""
    o=run(PY,KIT/'voice.py',D).strip();J=json.load(open(D/'story.json'))
    for _ in range(4):
        V=json.load(open(D/'vo/words.json'));dur=V[-1]['end']+J.get('tail',1.4)
        if dur<=29.95 or not any(l.get('answer') for l in J['lines']):break
        big=[l for l in J['lines'] if l.get('show',0)>.68]   # longer answers go first, then a faster voice
        if big:
            for l in big:l['show']=.68
            json.dump(J,open(D/'story.json','w'),indent=1,ensure_ascii=False);o=run(PY,KIT/'voice.py',D).strip();continue
        talk=sum(v['end']-v['at'] for v in V[1:] if v['say']);k=talk/(talk-(dur-29.8))
        if k>1.25 or max(l.get('speed',1.15) for l in J['lines'][1:])*k>1.56:o+=f'\nCHECK: {dur:.1f}s. Shorten the questions (7 words or fewer)';break
        for l in J['lines'][1:]:l['speed']=round(l.get('speed',1.15)*k,3)   # never the opening line: it must stay clear
        json.dump(J,open(D/'story.json','w'),indent=1,ensure_ascii=False);o=run(PY,KIT/'voice.py',D).strip()
    q=[l for l in J['lines'] if l.get('answer')];V=json.load(open(D/'vo/words.json'));spare=29.75-(V[-1]['end']+J.get('tail',1.4))
    if q and spare>.15 and 'CHECK' not in o:   # spare time goes to the answers, so they stay up longer
        for l in q:l['show']=round(min(1.1,l.get('show',.68)+spare/len(q)),2)
        json.dump(J,open(D/'story.json','w'),indent=1,ensure_ascii=False);o=run(PY,KIT/'voice.py',D).strip()
    return o
def sync(D):
    for f in('kit.js','finish.js','d3.js','three.module.min.js','objects.js','quiz.js','index.html')+(('scenes.js','my_objects.js') if STUDIO else ()):shutil.copy(KIT/f,D/f)
    if (KIT/'photo_scenes.js').exists() and json.load(open(D/'story.json')).get('photo_reel'):shutil.copy(KIT/'photo_scenes.js',D/'scenes.js')   # real photos of a public figure
    read_whole(D)
    shutil.copytree(KIT/'fonts',D/'fonts',dirs_exist_ok=True);(D/'out').mkdir(exist_ok=True)
def sheet(D,ts,name,w=300,cols=6):
    q=D/'out'/('st_'+name);shutil.rmtree(q,ignore_errors=True);o=run('node','core/render/still.mjs',D,*[f'{t:.2f}' for t in ts],'--size','720x1280','--out',q)
    fs=sorted(q.glob('t_*.jpg'),key=lambda p:float(p.stem[2:]))
    if len(fs)<len(set(f'{t:.2f}' for t in ts)):sys.exit('stills missing:\n'+o[-1200:])
    a=[]
    for f in fs:a+=['-i',str(f)]
    n=len(fs);lay='|'.join(f'{(i%cols)*w}_{(i//cols)*(w*16//9)}' for i in range(n));fc=''.join(f'[{i}]scale={w}:{w*16//9}[a{i}];' for i in range(n))+''.join(f'[a{i}]' for i in range(n))+(f'xstack=inputs={n}:layout={lay}:fill=black' if n>1 else 'copy')
    run('ffmpeg','-v','error','-y',*a,'-filter_complex',fc,'-frames:v','1','-q:v','3',D/'out'/(name+'.jpg'));shutil.rmtree(q);return D/'out'/(name+'.jpg')
def info(D):
    js="import{openDemo,closeServer}from'./core/render/page.mjs';const d=await openDemo(process.argv[1],{w:360,h:640});const p=d.page||d;console.log('INFO'+JSON.stringify(await p.evaluate(()=>INFO())));await(d.browser||p.browser()).close();closeServer();process.exit(0)"
    m=re.search(r'INFO(\{.*\})',run('node','--input-type=module','-e',js,D,ok=False));return json.loads(m[1]) if m else None
ONES={w:i for i,w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
TENS={w:20+10*i for i,w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split())}
def tokens(s):
    """lower-case words, with spelled-out numbers turned into digits so 'forty three thousand' equals '43,000'"""
    s=re.sub(r'(?<=\d)\s*,\s*(?=\d{3})','',s.lower().replace('\u2019',"'").replace("'",'')).replace('-',' ');s=re.sub(r'\b(col|fav|hon|harb|flav|neighb)our',r'\1or',s).replace('grey','gray');w=re.findall(r'[a-z]+|\d+',s);out=[];i=0
    while i<len(w):
        if w[i] not in ONES and w[i] not in TENS:out.append(w[i]);i+=1;continue
        tot=cur=0
        while i<len(w):
            q=w[i]
            if q in ONES or q in TENS:
                v=ONES.get(q,TENS.get(q));cur=cur*100+v if v>=10 and 10<=cur<100 else cur+v
            elif q=='hundred':cur*=100
            elif q=='thousand':tot+=cur*1000;cur=0
            elif not(q=='and' and w[i-1] in('hundred','thousand') and i+1<len(w) and (w[i+1] in ONES or w[i+1] in TENS)):break
            i+=1
        out.append(str(tot+cur))
    return set(out)
BEG=re.compile(r"\b(comment (your|below|down|one|yes|if)|(drop|leave) (a|your) (comment|score)|(tag|send this to) (a|the|your|someone)|follow (me|us|for more|for part)|(like|share) (this|and|if)|one word\b|double tap)",re.I)
def attention(J,V):
    """the opening, the promise and the ending: see references/attention.md"""
    c=[];S=J.get('strategy') or {};miss=[k for k in('crazy','truth','feeling','loop','follow') if not str(S.get(k,'')).strip()]
    if miss:c.append('strategy is missing '+', '.join(miss)+' (references/attention.md)')
    a=J['lines'][0];n=len(a.get('say','').split());b=V[0]['end']
    if n>10 or b>3.3:c.append(f'opening line is {n} words, {b:.1f}s: 10 words and 3 seconds at most')
    if a.get('speed',1.15)>1.1:c.append('opening line is read too fast to be clear: speed 0.95-1.08')
    end=' '.join([l.get('say','') for l in J['lines'][-2:]]+[(J.get('quiz') or {}).get(k,'') for k in('pill','next')])
    for w,t in(('ending',end),('caption',J.get('caption',''))):
        m=BEG.search(t)
        if m:c.append(f'{w} asks for a favour ("{m[0]}"): give a reason to come back instead')
    return c
def checks(D):
    V=json.load(open(D/'vo/words.json'));J=json.load(open(D/'story.json'));dur=V[-1]['end']+J.get('tail',1.4);c=[]
    top=J.get('max',30)
    if not 15<=dur<=top+.05:c.append(f'length {dur:.1f}s, aim for 15-{top}')
    sp_=[l.get('speed',1.15) for l in J['lines']];pi=[l.get('pitch',0) for l in J['lines']]
    if not J.get('one_voice') and len({l.get('feel') for l in J['lines']})<3 and (len(set(sp_))<3 or max(pi)-min(pi)<1):c.append('voice direction is flat: vary speed, pitch and gap between lines')
    wps=sum(len(l['say'].split()) for l in J['lines'])/dur
    if wps>3.5:c.append(f'{wps:.1f} words a second is a rush: cut words, do not speed up')
    if not STUDIO:c+=attention(J,V)
    I=info(D)
    if I:
        json.dump(I.get('tr',[]),open(D/'out/cuts.json','w'));kinds={q for q,_ in I['tr'][1:]}-{'cut'}
        if len(kinds)<4:c.append(f'only {len(kinds)} kinds of transition: use at least 4')
        for n,a,b in I['cut']:
            if b-a>(6.5 if any(l.get('answer') for l in J['lines']) else 5.8 if STUDIO else 3) and a!=I['cut'][-1][1]:c.append(f'picture "{n}" holds {b-a:.1f}s: split it or add a camera change')
        for v in V:
            if v.get('answer') and v.get('think',3)<3:c.append(f"{v['id']}: give 3 seconds to think")
        for l in J['lines']:
            if l.get('ask') and len(' '.join(l['ask']).split())>9:c.append(f"{l['id']}: the question is long. Aim for 7 words")
        N=[n for n,_,_ in I['cut']];twice=sorted({n for n in N if N.count(n)>1})
        if twice and not any(l.get('answer') for l in J['lines']):c.append(f'the same picture appears twice: {twice}. Draw a different one each time')
        if len({n for n,_,_ in I['cut']})<6:c.append('fewer than 6 different pictures')
        for s,a,b in I['caps']:
            if b-a<.28:c.append(f'caption "{s}" shows only {b-a:.2f}s: merge it with its neighbour')
    else:c.append('could not read the cut list (page error?)')
    return dur,I,c
def draft(D,keep):
    sync(D)
    if not keep:print(record(D))
    dur,I,c=checks(D);[print('CHECK:',q) for q in c];ts=[0]
    if I:
        for n,a,b in I['cut']:ts+=[a+(b-a)*.45,b-.08] if b-a>1.3 else [a+(b-a)*.6]
        print(' '.join(f'{n}:{a:.1f}-{b:.1f}' for n,a,b in I['cut']))
    print(f'{dur:.1f}s ->',sheet(D,ts,'draft'))
PLAIN='-add-your-music.mp4'
def versions(J):
    """both = full mix plus a second file without music; plain = only the one without music (voice and loud transition sounds); music = only the full mix. Set "versions" in story.json, or once for every video in ~/.config/reel-master.json"""
    f=Path.home()/'.config/reel-master.json';v=J.get('versions') or (json.load(open(f)).get('versions') if f.exists() else None) or 'both'
    if v not in('both','plain','music'):sys.exit(f'versions must be both, plain or music, not {v}')
    return v
def build(D,keep):
    sync(D);J=json.load(open(D/'story.json'));out=D/(J['slug']+'.mp4')
    if not keep or not (D/'vo/words.json').exists():record(D)
    dur,I,c=checks(D)
    if not 15<=dur<=J.get('max',30)+.05:sys.exit(f"STOP: {dur:.1f}s. This video must be 15 to {J.get('max',30)} seconds. Change the words and draft again.")
    with cf.ThreadPoolExecutor(2) as ex:
        a=ex.submit(run,PY,KIT/'score.py',D);b=ex.submit(run,'node','core/render/video.mjs',D,'--size','1440x2560','--fps','30','--workers',os.environ.get('WORKERS','5'),'--out',D/'out/video.mp4');a.result();b.result()
    run('sh','core/render/mux.sh',D/'out/video.mp4',D/'out'/('mix_plain.wav' if versions(J)=='plain' else 'mix.wav'),D/'out/master.mp4','30','0')
    run('ffmpeg','-v','error','-y','-i',D/'out/master.mp4','-c:v','libx264','-preset','fast','-crf','20','-maxrate','15M' if dur>31 else '20M','-bufsize','30M' if dur>31 else '40M','-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',out)
    # the second version: same picture, voice and transition sounds only, ready for a track in the Instagram app
    if versions(J)=='both':run('sh','core/render/mux.sh',out,D/'out/mix_plain.wav',D/'out/plain.mp4','30','0');run('ffmpeg','-v','error','-y','-i',out,'-i',D/'out/plain.mp4','-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',D/(J['slug']+PLAIN))
    else:(D/(J['slug']+PLAIN)).unlink(missing_ok=True)   # no old second version next to a new video
    for f in('video.mp4','master.mp4','plain.mp4'):(D/'out'/f).unlink(missing_ok=True)
    verify(D,dur,I,c)
def verify(D,dur,I,c):
    J=json.load(open(D/'story.json'));out=D/(J['slug']+'.mp4');R=[];ok=lambda n,v,d:R.append(f"{'PASS' if v else 'FAIL'} {n}: {d}")
    def probe():
        p=json.loads(sp.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)],capture_output=True,text=True).stdout);v=p['streams'][0];d=float(p['format']['duration']);mb=int(p['format']['size'])/1e6
        ok('format',(v['width'],v['height'],v['r_frame_rate'])==(1440,2560,'30/1') and 15<=d<=J.get('max',30)+.1 and mb<95,f"{v['width']}x{v['height']} {d:.1f}s {mb:.0f} MB")
    def loud():
        q=run('ffmpeg','-hide_banner','-i',out,'-af','ebur128=peak=true','-vn','-f','null','-');i=float(re.findall(r'I:\s+(-[\d.]+)',q)[-1]);p=float(re.findall(r'Peak:\s+(-?[\d.]+)',q)[-1]);ok('loudness',abs(i+14)<1.1 and p<-.9,f'{i} LUFS, peak {p}')
    def black():
        q=run('ffmpeg','-hide_banner','-i',out,'-vf','scale=360:-1,blackdetect=d=0.1:pix_th=0.05,freezedetect=n=-60dB:d=0.6','-an','-f','null','-');b=re.findall(r'(?:black|freeze)_start[:=]\s*([\d.]+)',q);ok('no black or frozen frames',not b,b or 'clean')
    def heard():
        code="import sys;from faster_whisper import WhisperModel;s,_=WhisperModel('small.en',device='cpu',compute_type='int8').transcribe(sys.argv[1]);print('HEARD'+' '.join(q.text for q in s))"
        h=run(PY,'-c',code,out).split('HEARD')[-1];U=lambda s:set().union(*map(tokens,re.split(r'[.!?]+',s)));h=re.sub(r'\[\d{4}-.*','',h);say=U(' '.join(l['say'] for l in J['lines']));miss=sorted(w for w in say-U(h) if len(w)>3 or w.isdigit());ok('narration understood',len(miss)<=max(2,len(say)*.08),(f'not matched: {miss}' if miss else 'all words')+' | heard: '+h.strip())
        if not STUDIO:
            bad=sorted(w for w in U(J['lines'][0]['say'])-U(h) if len(w)>2 or w.isdigit());ok('opening line clear',not bad,f'misheard {bad}: reword or slow it down' if bad else 'every word')
    def twin():
        p=D/(J['slug']+PLAIN)
        if versions(J)!='both' or not (D/'out/mix_plain.wav').exists():return   # made before there were two versions
        if not p.exists():return ok('version for your own music',False,'missing')
        q=run('ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-vn','-f','null','-');i=float(re.findall(r'I:\s+(-[\d.]+)',q)[-1]);d=[float(run('ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f).strip().split()[-1]) for f in(out,p)];ok('version for your own music',abs(i+14)<1.6 and abs(d[0]-d[1])<.1,f'voice and transition sounds only, {i} LUFS')
    with cf.ThreadPoolExecutor(5) as ex:[q.result() for q in [ex.submit(g) for g in(probe,loud,black,heard,twin)]]
    ok('pacing and captions',not c,'; '.join(c) or f"{len(I['cut'])} shots, longest {max(b-a for _,a,b in I['cut']):.1f}s")
    print('\n'.join(R));print(out)
    if (HERE/'review.py').exists():print(f'NEXT: judge it and fix the weakest points: {HERE}/review.py measure {D}  (references/improve.md)')
def photo(D,only):
    sync(D);J=json.load(open(D/'story.json'));out=D/(J['slug']+'.mp4');t=0;V=[]
    for q in J['slides']:V.append(dict(id=q['id'],at=round(t,3),end=round(t+q.get('hold',2.1),3),words=[],cap=q.get('cap'),capY=q.get('capY')));t+=q.get('hold',2.1)
    (D/'vo').mkdir(exist_ok=True);json.dump(V,open(D/'vo/words.json','w'));ends=[v['end']-.12 for v in V]
    c=[f"slide {q['id']} holds {q.get('hold',2.1)}s, too short to read" for q in J['slides'] if q.get('hold',2.1)<1.6]
    if not 15<=t<=30:c.append(f'length {t:.1f}s, must be 15-30: add pictures or hold them longer')
    if J.get('tail')!=0:c.append('set "tail": 0')
    [print('CHECK:',q) for q in c];print(sheet(D,ends,'draft',w=420,cols=3))
    if only:return
    if not 15<=t<=30:sys.exit(f'STOP: {t:.1f}s. Every video must be 15 to 30 seconds.')
    tmp=D/'out/slides';shutil.rmtree(tmp,ignore_errors=True)
    with cf.ThreadPoolExecutor(2) as ex:
        a=ex.submit(run,'node','core/render/video.mjs',D,'--size','1440x2560','--fps','30','--workers',os.environ.get('WORKERS','5'),'--out',D/'out/video.mp4')
        b=ex.submit(run,'node','core/render/still.mjs',D,*[f'{q:.2f}' for q in ends],'--size','1440x2560','--out',tmp);a.result();b.result()
    run('ffmpeg','-v','error','-y','-i',D/'out/video.mp4','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-shortest','-c:v','libx264','-preset','fast','-crf','19','-maxrate','20M','-bufsize','40M','-vf','scale=out_range=tv:out_color_matrix=bt709,format=yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','128k','-movflags','+faststart',out);(D/'out/video.mp4').unlink()
    S=D/'slides';S.mkdir(exist_ok=True)
    for i,p in enumerate(sorted(tmp.glob('t_*.jpg'),key=lambda p:float(p.stem[2:])),1):run('ffmpeg','-v','error','-y','-i',p,'-vf','crop=1440:1800:0:380,scale=1080:1350:flags=lanczos','-q:v','2',S/f'{i}.jpg')
    shutil.rmtree(tmp);p=json.loads(sp.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)],capture_output=True,text=True).stdout);v=p['streams'][0];d=float(p['format']['duration']);mb=int(p['format']['size'])/1e6
    q=run('ffmpeg','-hide_banner','-i',out,'-vf','scale=360:-1,blackdetect=d=0.1:pix_th=0.05,freezedetect=n=-60dB:d=1','-an','-f','null','-');b=re.findall(r'(?:black|freeze)_start[:=]\s*([\d.]+)',q);n=len(list(S.glob('*.jpg')))
    for name,good,det in(('format',(v['width'],v['height'],v['r_frame_rate'])==(1440,2560,'30/1') and mb<95 and abs(d-t)<.15,f"{v['width']}x{v['height']} {d:.1f}s {mb:.0f} MB"),('no black or frozen frames',not b,b or 'clean'),('carousel stills',n==len(V),f'{n} at 1080x1350'),('reading time',not c,'; '.join(c) or 'ok')):print('PASS' if good else 'FAIL',name+':',det)
    print(out)
if __name__=='__main__':
    if len(sys.argv)<3:sys.exit(__doc__)
    cmd,D=sys.argv[1],Path(sys.argv[2]).resolve();keep='--keep-voice' in sys.argv
    if cmd=='new':
        D.mkdir(parents=True,exist_ok=True)
        for f in('story.json','scenes.js'):
            if not (D/f).exists():shutil.copy(KIT/('example-photo' if '--photo' in sys.argv else 'example-quiz' if '--quiz' in sys.argv else 'example-motion')/f,D/f)
        sync(D);print('edit',D/'story.json','and',D/'scenes.js')
    elif cmd=='voice':sync(D);print(record(D))
    elif cmd=='draft':draft(D,keep)
    elif cmd=='look':sync(D);print(sheet(D,[float(q) for q in sys.argv[3:] if q[0]!='-'],'look'))
    elif cmd=='build':build(D,keep)
    elif cmd=='photo':photo(D,'--draft' in sys.argv)
    elif cmd=='check':verify(D,*checks(D))
    else:sys.exit(__doc__)
