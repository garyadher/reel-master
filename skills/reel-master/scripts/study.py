#!/usr/bin/env python3
"""study.py: take a strong reel apart, then hold yours against it.
look <video file> [name]          cuts, pace, opening, words, movement + shots.jpg and opening.jpg to look at
note <name> views=1000 why="..."  add its real numbers and what makes it work
against <project|mp4> [name ...]  your reel beside the studied ones (all of them if no name is given)
list                              everything studied so far
Works on a video file you already have (a screen recording is fine). It downloads nothing.
Results are private: they live next to the scorecard (see review.py), never in a shared repository.
See references/study.md"""
import json,os,re,subprocess as sp,sys,concurrent.futures as cf
from pathlib import Path
_own=Path.home()/'Claude/Code/reel-scorecard'
HOME=Path(os.environ.get('REEL_SCORECARD') or (_own if _own.exists() else Path.home()/'reel-scorecard')).expanduser();LIB=HOME/'studied'
W,H,F=54,96,30
def shape(b):
    import numpy as np
    n=W*H*3;f=np.frombuffer(b,np.uint8);return f[:len(f)//n*n].reshape(-1,H,W,3)
def frames(m):
    """the whole video as tiny colour pictures, 30 a second"""
    import numpy as np
    r=sp.run(['ffmpeg','-v','error','-i',str(m),'-vf',f'fps={F},scale={W}:{H}:flags=area','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True);f=shape(r.stdout)
    if len(f)<2*F:sys.exit(f'could not read {m} {r.stderr.decode()[-200:]}')
    return f
def changes(f):
    """when the picture changes, in seconds. Compares 0.2 s before with 0.2 s after, so fast slides and wipes count once and slow camera moves don't.
    Checked on 22 reels with known cut lists: about 95 of 100 cuts found; the rest of what it reports is a real change inside a picture"""
    import numpy as np
    q=f.astype(int)//43;i=q[...,0]*36+q[...,1]*6+q[...,2];n=len(f);k=F//5
    h=np.stack([np.bincount(a.ravel(),minlength=216) for a in i])/(W*H);s=f.reshape(n,12,8,9,6,3).mean((2,4)).reshape(n,-1)
    a,b=np.maximum(0,np.arange(n)-k),np.minimum(n-1,np.arange(n)+k-1)
    D=.3*np.abs(h[a]-h[b]).sum(1)+2.2*np.abs(s[a]-s[b]).mean(1)/255;D[0]=0;D=np.convolve(D,np.ones(5)/5,'same');out=[]
    for p in sorted(np.flatnonzero(D>=.4),key=lambda p:-D[p]):   # strongest first, 0.4 s apart, standing out from what surrounds it
        if D[p]<D[max(0,p-1):p+2].max() or any(abs(p-o)<.4*F for o in out):continue
        side=[]
        for d in(-1,1):
            j=p;low=D[p]
            while 0<=j+d<n and D[j+d]<=D[p]:j+=d;low=min(low,D[j])
            side.append(low)
        if D[p]-max(side)>=.15:out.append(int(p))
    return [round(p/F,2) for p in sorted(out)]
def movement(f):
    """average movement, and stretches of 0.8 s or more where almost nothing moves"""
    import numpy as np
    g=f[::3].astype(float).mean(3);d=np.abs(np.diff(g,axis=0)).mean((1,2));still=[];i=0
    while i<len(d):
        j=i
        while j<len(d) and d[j]<.9:j+=1
        if j-i>=8:still.append([round(i/10,1),round(j/10,1)])
        i=max(j,i+1)
    return round(float(d[:20].mean()),1),round(float(d.mean()),1),still
def words(m):
    if not sp.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',str(m)],capture_output=True,text=True).stdout.strip():return []
    try:from faster_whisper import WhisperModel
    except ImportError:print('note: no speech reading (faster_whisper is missing)');return []
    s,_=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=6).transcribe(str(m),word_timestamps=True,vad_filter=True)
    return [[w.word.strip(),round(float(w.start),2),round(float(w.end),2)] for q in s for w in q.words]
def talk(T):
    if not T:return {'speech':False}
    n=next((i for i,w in enumerate(T) if re.search(r'[.!?]["\u201d]?$',w[0])),min(len(T),14)-1);gap=max([(round(b[1]-a[2],2),a[2]) for a,b in zip(T,T[1:])]+[(0,0)])
    return {'speech':True,'opening_line':' '.join(w[0] for w in T[:n+1]),'opening_ends':T[n][2],'talk_starts':T[0][1],'words_a_second':round(len(T)/max(.5,T[-1][2]-T[0][1]),1),'longest_pause':list(gap),'questions':sum(w[0].endswith('?') for w in T),'says_you':sum(re.sub(r"[^a-z]","",w[0].lower()) in('you','your','youre','youve') for w in T)}
def facts(m,T=None):
    with cf.ThreadPoolExecutor(2) as ex:
        w=ex.submit(words,m) if T is None else None;f=frames(m);c=changes(f);T=w.result() if w else T
    d=round(len(f)/F,1);e=[0,*c,d];hold=[b-a for a,b in zip(e,e[1:])];a,b,still=movement(f)
    return {'seconds':d,'pictures':len(c)+1,'seconds_a_picture':round(d/(len(c)+1),1),'longest_hold':round(max(hold),1),'first_change':c[0] if c else None,'changes_in_first_6s':sum(q<6 for q in c),'movement_first_2s':a,'movement_whole':b,'still_spots':still,**talk(T)},c,T
def grid(m,ts,out,w,cols):
    """one picture per time, in reading order"""
    h=w*8//9*2
    def one(t):return sp.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',str(m),'-frames:v','1','-vf',f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:-1:-1,format=yuvj420p','-f','image2pipe','-c:v','mjpeg','-q:v','3','-'],capture_output=True).stdout
    with cf.ThreadPoolExecutor(4) as ex:P=[p for p in ex.map(one,ts) if p]
    sp.run(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-i','-','-vf',f'tile={cols}x{-(-len(P)//cols)}:padding=6','-frames:v','1','-q:v','3',str(out)],input=b''.join(P),check=True)
def safe(s):return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:60] or 'reel'
def look(p,name=None):
    m=Path(p).expanduser().resolve()
    if not m.is_file():sys.exit(f'no video file at {p}. Save or screen-record the reel first: this tool downloads nothing.')
    D=LIB/safe(name or m.stem);D.mkdir(parents=True,exist_ok=True);o,c,T=facts(m);old=json.load(open(D/'study.json')) if (D/'study.json').exists() else {}
    e=[0,*c,o['seconds']];mid=[a+(b-a)*.6 for a,b in zip(e,e[1:])]
    with cf.ThreadPoolExecutor(2) as ex:
        [q.result() for q in(ex.submit(grid,m,mid,D/'shots.jpg',200,8),ex.submit(grid,m,[i*.4 for i in range(10) if i*.4<o['seconds']-.1],D/'opening.jpg',260,5))]
    json.dump({'facts':o,'changes':c,'notes':old.get('notes',{})},open(D/'study.json','w'),indent=1,ensure_ascii=False)
    (D/'words.txt').write_text('\n'.join(f'{a:6.2f}  {w}' for w,a,_ in T))
    print(json.dumps(o,indent=1,ensure_ascii=False));print('picture changes at',*c);print(f'LOOK: {D}/opening.jpg (first 4 seconds), {D}/shots.jpg (every picture)\nREAD: {D}/words.txt\nNEXT: study.py note {D.name} views=... why="..."  (references/study.md)')
def studied(names=()):
    o={p.parent.name:json.load(open(p)) for p in sorted(LIB.glob('*/study.json'))};miss=[n for n in names if safe(n) not in o]
    if miss:sys.exit(f'not studied yet: {miss}. Have: {list(o)}')
    return {k:v for k,v in o.items() if not names or k in map(safe,names)}
def note(name,kv):
    studied([name]);f=LIB/safe(name)/'study.json';J=json.load(open(f))
    for q in kv:
        if '=' not in q:sys.exit(f'use name=value, not {q}')
        k,x=q.split('=',1);J['notes'][k]=float(x.replace(',','')) if re.fullmatch(r'[\d.,]*\d[\d.,]*',x) else x
    json.dump(J,open(f,'w'),indent=1,ensure_ascii=False);print(name,J['notes'])
ROWS=(('seconds','length'),('seconds_a_picture','seconds a picture'),('longest_hold','longest hold'),('first_change','first change at'),('changes_in_first_6s','changes in first 6 s'),('opening_ends','opening line ends'),('words_a_second','words a second'),('longest_pause','longest pause'),('says_you','says "you"'),('movement_first_2s','movement, first 2 s'),('movement_whole','movement, whole'))
def against(p,names):
    import statistics as st
    S=studied(names)
    if not S:sys.exit('nothing studied yet: study.py look <video>')
    p=Path(p).expanduser().resolve()
    if p.is_dir():
        s=p/'story.json';m=p/(json.load(open(s))['slug']+'.mp4') if s.exists() else next(iter(sorted(p.glob('*.mp4'))),p/'missing.mp4')
        if not m.exists():m=m.with_name(m.stem+'-add-your-music.mp4')
    else:m=p
    if not m.is_file():sys.exit(f'no finished video in {p}')
    o,_,_=facts(m);v=lambda q,k:(q.get(k)[0] if isinstance(q.get(k),list) else q.get(k))
    print(f"{'':22}{'yours':>9}{'studied':>9}   lowest to highest, {len(S)} reel{'s'*(len(S)>1)}")
    for k,n in ROWS:
        X=[v(q['facts'],k) for q in S.values()];X=[x for x in X if x is not None];y=v(o,k)
        if not X or y is None:continue
        a,b=min(X),max(X);print(f"{n:22}{y:>9}{round(st.median(X),1):>9}   {a} to {b}{'   <- outside' if len(X)>4 and not a<=y<=b else ''}")
    print(f"your opening: {o.get('opening_line','(no speech)')}");[print(f"{k}: {q['facts'].get('opening_line','(no speech)')}  | why: {q['notes'].get('why','not noted')}") for k,q in S.items()]
    print('A difference is a question, not a fault.'+(' With fewer than 5 studied reels, treat these as examples, not a rule.' if len(S)<5 else ''))
def show():
    for k,q in studied().items():o=q['facts'];n=q['notes'];print(f"{k[:36]:36} {o['seconds']:>5}s  {o['seconds_a_picture']}s a picture  views {n.get('views','-')}  {n.get('why','')}")
# ---- look-alike pictures, used by review.py
def prints(f,c):
    """a small fingerprint of every picture, without the subtitle area"""
    import numpy as np
    e=[0,*c,len(f)/F];o=[]
    for a,b in zip(e,e[1:]):
        g=f[min(len(f)-1,int((a+(b-a)*.6)*F))][8:68].astype(float);o.append([round((a+b)/2,1),g[:60,:].reshape(12,5,9,6,3).mean((1,3)).round().astype(int).ravel().tolist()])
    return o
def alike_all(P,Q):
    """every picture of P against every picture of Q, 0 to 1: same layout and same colours. 0.9 or more is the same picture (checked on 8,900 pairs)"""
    import numpy as np
    A,B=(np.array([q[1] for q in p],float) for p in(P,Q));X,Y=(m.reshape(len(m),-1,3).mean(2) for m in(A,B));X,Y=(m-m.mean(1,keepdims=True) for m in(X,Y))
    n=np.sqrt((X*X).sum(1)[:,None]*(Y*Y).sum(1)[None]);r=np.where(n>1500,X@Y.T/np.maximum(n,1),0);d=np.abs(A[:,None]-B[None]).mean(2);return np.clip(r,0,None)*np.clip(1-d/120,0,None)
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0] not in('look','note','against','list') or (a[0]!='list' and len(a)<2):sys.exit(__doc__)
    {'look':lambda:look(*a[1:3]),'note':lambda:note(a[1],a[2:]),'against':lambda:against(a[1],a[2:]),'list':show}[a[0]]()
