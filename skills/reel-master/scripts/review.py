#!/usr/bin/env python3
"""review.py: judge every finished video, and carry the lessons into the next one.
open                       lessons still open. Read them BEFORE writing the next script
measure <project|mp4>      numbers anyone can check + out/flow.jpg (2 pictures a second) to look at
log <project>              save <project>/review.json to the private scorecard (refuses a lazy review)
stats <slug> k=v ...       add real results: views reach avg_watch skip shares saves likes comments follows, drop="0:05 logo"
trial <slug> 1 views=210 skip=62 watch=9 shares=3   results of one opening; with two or more it names the winner
board                      every video: own score beside real results
remember <project|mp4> ... note the pictures of earlier videos, so measure can warn when one comes back (log does it by itself)
The scorecard holds private statistics. It lives in $REEL_SCORECARD, or ~/reel-scorecard, never in a shared repository.
See references/improve.md for the scores and what they mean."""
import json,os,re,subprocess as sp,sys,datetime
from pathlib import Path
_own=Path.home()/'Claude/Code/reel-scorecard'
HOME=Path(os.environ.get('REEL_SCORECARD') or (_own if _own.exists() else Path.home()/'reel-scorecard')).expanduser();LOG=HOME/'log.json'
PARTS=('stop','hold','payoff','share','clear','picture','sound','audience','mirror')
def load():return json.load(open(LOG)) if LOG.exists() else {'videos':{},'lessons':[]}
def save(B):
    HOME.mkdir(parents=True,exist_ok=True);t=LOG.with_suffix('.tmp');json.dump(B,open(t,'w'),indent=1,ensure_ascii=False);t.replace(LOG)
def find(p):
    p=Path(p).expanduser().resolve()
    if p.is_file():return p.parent,p
    s=p/'story.json';m=p/(json.load(open(s))['slug']+'.mp4') if s.exists() else None
    if not s.exists():m=next((q for q in sorted(p.glob('*.mp4')) if not q.stem.endswith('add-your-music')),None)   # a folder with only the finished videos
    if not m or not m.exists():sys.exit(f'no finished video in {p}')
    return p,m
BASE=lambda s:re.sub(r'(-add-your-music|-opening-\d+|-v\d+|-test)+$','',s)
def is_quiz(D,m):
    """a quiz repeats its layout on purpose, so its pictures are not compared"""
    s=D/'story.json';J=json.load(open(s)) if s.exists() else {}
    return m.stem.startswith(J.get('slug','?')) and any(l.get('answer') for l in J.get('lines',[]))
def pictures(D,m):
    import study
    if is_quiz(D,m):return None
    f=study.frames(m);return study.prints(f,study.changes(f))
def seen_before(m,f):
    import study
    P=study.prints(f,study.changes(f));A=study.alike_all(P,P)
    o=[f'the pictures at {a[0]} s and {P[j][0]} s look the same' for i,a in enumerate(P) for j in range(i+1,len(P)) if A[i,j]>=.9];f=HOME/'pictures.json'
    for n,Q in (json.load(open(f)) if f.exists() else {}).items():
        if BASE(n)==BASE(m.stem):continue
        A=study.alike_all(P,Q)
        o+=[f'the picture at {a[0]} s was already used in {n} ({Q[A[i].argmax()][0]} s)' for i,a in enumerate(P) if A[i].max()>=.9]
    return o
def remember(*V):
    f=HOME/'pictures.json';B=json.load(open(f)) if f.exists() else {}
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(4) as ex:R=list(ex.map(lambda q:(q[1],pictures(*q)),map(find,V)))
    for m,P in R:
        if P:B[BASE(m.stem)]=P;print(f'{BASE(m.stem)}: {len(P)} pictures noted')
        else:print(f'{m.stem}: a quiz, left out')
    HOME.mkdir(parents=True,exist_ok=True);t=f.with_suffix('.tmp');json.dump(B,open(t,'w'));t.replace(f)
def measure(p):
    import numpy as np
    D,m=find(p);W,H,F=90,160,10
    import study,tempfile
    q=is_quiz(D,m);(D/'out').mkdir(exist_ok=True);fl=D/'out/flow.jpg'
    sec=float(sp.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',str(m)],capture_output=True,text=True).stdout.strip().split('\n')[0].strip(',') or 0)
    with tempfile.TemporaryDirectory() as td:   # the video is decoded once, and everything below is fed from that one pass
        g,c=Path(td)/'g',Path(td)/'c';n=max(1,int(round(sec,1)*2));k=2 if q else 3
        fc=f'[0:v]split={k}[a][b]'+('' if q else '[d]')+f';[a]fps={F},scale={W}:{H},format=gray[x];[b]fps=2,scale=150:-1,tile=12x{-(-n//12)}[y]'+('' if q else f';[d]fps={study.F},scale={study.W}:{study.H}:flags=area,format=rgb24[z]')
        sp.run(['ffmpeg','-v','error','-y','-i',str(m),'-filter_complex',fc,'-map','[x]','-f','rawvideo',str(g),'-map','[y]','-frames:v','1','-q:v','3',str(fl)]+([] if q else ['-map','[z]','-f','rawvideo',str(c)]),check=True)
        raw=g.read_bytes();tiny=None if q else c.read_bytes()
    f=np.frombuffer(raw,np.uint8)
    f=f[:len(f)//(W*H)*(W*H)].reshape(-1,H,W).astype(float)
    if len(f)<F*2:sys.exit('could not read the video')
    d=np.abs(np.diff(f,axis=0)).mean((1,2));still=[];i=0
    while i<len(d):   # stretches of 0.8 s or more where almost nothing moves
        j=i
        while j<len(d) and d[j]<.9:j+=1
        if j-i>=.8*F:still.append([round(i/F,1),round(j/F,1)])
        i=max(j,i+1)
    o={'seconds':round(len(f)/F,1),'movement_first_2s':round(float(d[:2*F].mean()),1),'movement_whole':round(float(d.mean()),1),'still_spots':still}
    w=D/'vo/words.json';s=D/'story.json';c=D/'out/cuts.json'
    if m.parent==D and w.exists() and s.exists():
        V=json.load(open(w));J=json.load(open(s));L=J['lines'];talk=[(len(l['say'].split())/max(.1,v['end']-v['at'])) for l,v in zip(L,V) if l.get('say')]
        o['opening_line_seconds']=round(V[0]['end'],1);k=next((v['at'] for l,v in list(zip(L,V))[1:] if not l.get('card')),None)
        o['second_new_thing_at']=k and round(k,1);o['words_a_second']=[round(min(talk),1),round(max(talk),1)]
    if c.exists():
        C=[a for _,a in json.load(open(c))];o['pictures']=len(C);o['pictures_in_first_6s']=sum(a<6 for a in C)
    hint=[]
    if o['movement_first_2s']<2:hint.append('the first 2 seconds barely move')
    if o.get('opening_line_seconds',0)>3.3:hint.append(f"opening line ends at {o['opening_line_seconds']}s, aim for 3")
    if (o.get('second_new_thing_at') or 0)>5:hint.append(f"nothing new until {o['second_new_thing_at']}s: move the next surprise up")
    if still:hint.append(f'still spots: {still}')
    hint+=[] if q else seen_before(m,study.shape(tiny))
    o['look_at']=hint;print(json.dumps(o,indent=1));print(fl);return o
def log(p):
    D,m=find(p);r=D/'review.json'
    if not r.exists():sys.exit(f'write {r} first (references/improve.md)')
    R=json.load(open(r));B=load();slug=m.stem;bad=[]
    if not str(R.get('hook','')).strip():bad.append('hook: name the family from references/hooks.md')
    for k in PARTS:
        q=(R.get('scores') or {}).get(k)
        if not(isinstance(q,list) and len(q)==2 and isinstance(q[0],(int,float)) and 1<=q[0]<=10 and len(str(q[1]))>14):bad.append(f'scores.{k} needs [1-10, "what you saw, and when"]')
    im=R.get('improve') or []
    if len(im)<3:bad.append('name at least 3 things to improve: no video is finished')
    for i,q in enumerate(im):
        if not(q.get('weak') and q.get('fix') and q.get('when') in('now','next')):bad.append(f'improve[{i}] needs weak, fix and when ("now" or "next")')
    a=R.get('answers') or {}
    for l in B['lessons']:
        if l['open'] and l['from']!=slug and not str(a.get(l['id'],'')).strip():bad.append(f"answers.{l['id']} missing: {l['fix']}")
    if bad:sys.exit('NOT SAVED\n- '+'\n- '.join(bad))
    B['lessons']=[l for l in B['lessons'] if l['from']!=slug]   # logging the same video again replaces its lessons
    for l in B['lessons']:
        v=str(a.get(l['id'],''))
        if v:l['answer']={'video':slug,'text':v};l['open']=not re.match(r'(done|dropped)\b',v,re.I)
    n=max([int(l['id'][1:]) for l in B['lessons']]+[0])
    for q in im:
        if q['when']=='next':n+=1;B['lessons'].append({'id':f'L{n}','from':slug,'weak':q['weak'],'fix':q['fix'],'open':True})
    t=round(sum(R['scores'][k][0] for k in PARTS)/len(PARTS),1)
    old=B['videos'].get(slug,{});B['videos'][slug]={**old,'at':old.get('at') or datetime.datetime.now().isoformat(timespec='seconds'),'score':t,'hook':R['hook'],'scores':R['scores'],'improve':im,'compared':R.get('compared',''),'measured':R.get('measured',{})}
    save(B);remember(p);print(f'SAVED {slug}: {t}/10');show(B)
def show(B=None):
    B=B or load();o=[l for l in B['lessons'] if l['open']]
    print('Lessons for the next video:' if o else 'No open lessons.');[print(f"{l['id']} ({l['from']}): {l['weak']} -> {l['fix']}") for l in o]
    h=[f"{v['hook']} ({k})" for k,v in sorted(B['videos'].items(),key=lambda q:q[1].get('at','')) if v.get('hook')][-3:]
    if h:print('Hooks used last, pick another family:',', '.join(h))
def stats(slug,kv):
    B=load();v=B['videos'].setdefault(slug,{});s=v.setdefault('stats',{})
    for q in kv:
        if '=' not in q:sys.exit(f'use name=value, not {q}')
        k,x=q.split('=',1);s[k]=float(x.replace(',','')) if re.fullmatch(r'[\d.,]+',x) else x
    s['read_on']=str(datetime.date.today());save(B);print(slug,s)
def trial(slug,n,kv):
    """three openings of one reel, tested as trial reels. A small gap on a few hundred views is luck, so it says when nobody has won"""
    slug=re.sub(r'-opening-\d+$','',slug);B=load();T=B['videos'].setdefault(slug,{}).setdefault('trials',{});s=T.setdefault(str(int(n)),{})
    for q in kv:
        if '=' not in q:sys.exit(f'use name=value, not {q}')
        k,x=q.split('=',1);s[k]=float(x.replace(',','').rstrip('%'))
    save(B);R=[]
    for k,v in sorted(T.items()):
        w=v.get('views') or 0;print(f"opening {k}: {int(w):,} views, skipped {v.get('skip','?')}%, watched {v.get('watch','?')} s, shares per 100 views {100*v['shares']/w:.1f}" if w and 'shares' in v else f'opening {k}: {v}')
        if w and 'skip' in v:R.append((v['skip'],w,k))
    if len(R)<2:return print('Add views and skip for another opening to compare.')
    R.sort();(a,m,i),(b,w,j)=R[:2];gap=196*((a/100*(1-a/100)/m+b/100*(1-b/100)/w)**.5)
    print(f'WINNER: opening {i}. Its skip rate is {b-a:.0f} points lower than the next best.' if b-a>=gap else f'TOO CLOSE: opening {i} leads by {b-a:.0f} points, but with so few views {gap:.0f} or more is needed to be sure. Wait for more views, or choose the one with more shares per 100 views.')
def board():
    B=load()
    for k,v in sorted(B['videos'].items(),key=lambda q:-(q[1].get('stats',{}).get('views') or 0)):
        s=v.get('stats',{});w=s.get('views') or 0;p=lambda n:f"{100*s[n]/w:.2f}%" if w and isinstance(s.get(n),float) else '-'
        print(f"{k[:44]:44} score {v.get('score','-')!s:>4}  views {int(w):>9,}  shares {p('shares'):>6}  likes {p('likes'):>6}  watch {s.get('avg_watch','-')}  skip {s.get('skip','-')}  {s.get('drop','')}")
if __name__=='__main__':
    a=sys.argv[1:]
    if not a or a[0] not in('open','measure','log','stats','trial','board','remember') or (a[0] in('measure','log','stats','remember') and len(a)<2) or (a[0]=='trial' and (len(a)<4 or not a[2].isdigit())):sys.exit(__doc__)
    {'open':show,'board':board,'remember':lambda:remember(*a[1:]),'measure':lambda:measure(a[1]),'log':lambda:log(a[1]),'stats':lambda:stats(a[1],a[2:]),'trial':lambda:trial(a[1],a[2],a[3:])}[a[0]]()
