"""Directed narration. Each line in story.json has its own say, speed, pitch (semitones), gap (pause after, s) and optional voice and feel. voice.py <project>"""
import json,os,re,subprocess as sp,sys,numpy as np,soundfile as sf
D=sys.argv[1];LIB=os.environ['LIB'];J=json.load(open(D+'/story.json'));LN=J['lines']
if J.get('quiz'):LN[0]['quiz']=J['quiz']   # the drawing page reads words.json only
for l in LN:
    if l.get('ask'):l['say']=' '.join(l['ask'])   # quiz: the voice always reads the whole question, exactly as shown
os.makedirs(D+'/vo',exist_ok=True);dv=J.get('voice','bm_fable')
def service(l,cfg=[]):
    """"voice":"service:<name>" reads the line with your own local voice service (OpenAI speech format). See references/own-voice.md"""
    import time,urllib.request as U
    if not cfg:
        f=os.path.expanduser('~/.config/reel-master-voice.json');cfg.append(json.load(open(f)) if os.path.exists(f) else {})
    url=os.environ.get('VOICE_SERVICE') or cfg[0].get('url','http://127.0.0.1:8765/v1/audio/speech');q=dict(model=cfg[0].get('model','my-voice'),voice=l.get('voice',dv).split(':',1)[1],input=l.get('speak') or l['say'],response_format='wav',speed=l.get('speed',1.0),**({'seed':l['take']} if l.get('take') and isinstance(l['take'],int) else {}))
    for n in range(2):
        try:r=U.urlopen(U.Request(url,json.dumps(q).encode(),{'Content-Type':'application/json'}),timeout=900);break
        except OSError as x:
            if n or hasattr(x,'code') or not cfg[0].get('start'):sys.exit(f"line {l['id']}: the voice service at {url} did not answer ({x}). Start it, or choose a built-in voice")
            sp.run(cfg[0]['start'],check=False,capture_output=True)   # a list: the command and its words
    o=f"{D}/vo/{l['id']}.wav";sp.run(['ffmpeg','-v','error','-y','-i','-','-ac','1','-ar','24000',o],input=r.read(),check=True)
    if r.headers.get('X-Check','[]')!='[]':print(f"CHECK: {l['id']}: listen to this line, the voice service was not sure about it")
KEPT=[k for k in os.environ.get('KEEP_LINES','').split(',') if k and os.path.exists(f'{D}/vo/{k}.wav')]   # lines already recorded: the body of a reel stays the same when only the opening changes
OWN=[l for l in LN if l['say'] and l.get('voice',dv).startswith('service:')];KO=[l for l in LN if l['say'] and l not in OWN]
json.dump([dict(id=l['id'],text=l.get('speak') or l['say'],voice=l.get('voice',dv),speed=l.get('speed',1.15),lang='en-gb' if l.get('voice',dv)[0]=='b' else 'en-us') for l in KO if l['id'] not in KEPT],open(D+'/vo/lines.json','w'))
for l in OWN:
    if l['id'] not in KEPT:service(l)
if any(l['id'] not in KEPT for l in KO):
    r=sp.run([sys.executable,LIB+'/core/tts/tts.py',D+'/vo/lines.json',D+'/vo'],capture_output=True,text=True)
    if r.returncode:sys.exit(r.stderr[-800:])
# feel: reshapes the melody of the line (the voice stays the same person): semitones up, melody size, end drift, lift in the middle
FEEL=dict(flat=(-1.2,.6,-2.2,0),sad=(-2,.75,-3,.3),tender=(-.6,1,-1,.8),curious=(.2,1.35,1.8,.6),spark=(1.2,1.6,3,.8),excited=(2.2,1.6,.8,1.2),peak=(3,1.7,1.2,1.5),awe=(-.4,1.25,-.6,1.4),tense=(.6,1.2,-1.5,0),happy=(1.6,1.65,1,1.4),warm=(.2,1.35,-1,1.6))
wrong=[l['feel'] for l in LN if l.get('feel') and l['feel'] not in FEEL]
if wrong:sys.exit(f"unknown feel {wrong}. Use: {', '.join(FEEL)}")
def perform(src,out,feel):
    """True if the line was reshaped; without Praat the feel only moves the whole line up or down"""
    try:import parselmouth as pm;from parselmouth.praat import call
    except ImportError:print('note: feelings are weaker without the free praat-parselmouth package; run setup.sh again to add it');return False
    up,size,end,lift=FEEL[feel];s=pm.Sound(src);d=s.duration;m=call(s,'To Manipulation',.01,65,420);p=call(m,'Extract pitch tier');n=call(p,'Get number of points')
    if n<4:return False
    T=[call(p,'Get time from index',i) for i in range(1,n+1)];q=np.array([12*np.log2(call(p,'Get value at index',i)/100) for i in range(1,n+1)]);c=np.median(q);new=call('Create PitchTier','p',0,d)
    for x,v in zip(T,np.clip(q,c-9,c+9)):
        u=x/d;w=c+8.5*np.tanh((v-c)*size/8.5)+up+end*max(0,(u-.55)/.45)**1.5+lift*np.sin(np.pi*u);call(new,'Add point',x,float(np.clip(100*2**(w/12),68,480)))
    call([new,m],'Replace pitch tier');call(m,'Get resynthesis (overlap-add)').save(out,'WAV');return True
def script(say,w,a,b):
    """the words of the script with the times that were heard: captions show what you wrote, even if a name was misheard"""
    import difflib,re
    S=say.split();n=lambda x:re.sub(r"[^a-z0-9]","",x.lower());X=[n(x) for x in S];Y=[n(x[0]) for x in w];T=[None]*len(S)
    for o,i,j,k,m in difflib.SequenceMatcher(None,X,Y,False).get_opcodes():
        if o=='delete' or i==j:continue
        q=[len(x) or 1 for x in X[i:j]];s0,s1=w[k][1],w[m-1][2]
        for c in range(i,j):T[c]=(w[k+c-i][1],w[k+c-i][2]) if j-i==m-k else (s0+(s1-s0)*sum(q[:c-i])/sum(q),s0+(s1-s0)*sum(q[:c-i+1])/sum(q))
    for c in range(len(T)):   # a word nobody heard shares the space between its neighbours
        if T[c] is None:
            e=next((x for x in range(c,len(T)) if T[x]),len(T));p=T[c-1][1] if c else a;z=T[e][0] if e<len(T) else b;g=max(.05,(z-p)/(e-c));T[c]=(p,p+g)
    return [(x,round(p,2),round(q,2)) for x,(p,q) in zip(S,T)]
def crisp(y,sr,w,t):
    """no dragging: a gap inside a sentence shrinks to .09 s, a gap after . ! ? to .30 s. "pauses":"keep" on a line or at the top leaves them"""
    n=int(.01*sr);r=np.sqrt(np.array([np.mean(y[i:i+n]**2) for i in range(0,len(y)-n+1,n)])+1e-12);low=r<max(.004,.05*np.percentile(r,95));out=[];last=i=0
    while i<len(low):
        if not low[i]:i+=1;continue
        j=i
        while j<len(low) and low[j]:j+=1
        b=[q[0] for q in w if q[1]-t<i*.01-.04];keep=.30 if b and re.search(r'[.!?]["\u201d\u2019]?$',b[-1]) else .09
        if i and j<len(low) and (j-i)*.01>keep+.05:
            h=int(keep/2*sr);out.append(y[last:i*n+h].copy());last=j*n-h
        i=j
    if not out:return y
    out.append(y[last:].copy());f=int(.006*sr)
    for k,z in enumerate(out):
        if k:z[:f]*=np.linspace(0,1,f)
        if k<len(out)-1:z[-f:]*=np.linspace(1,0,f)
    return np.concatenate(out)
from faster_whisper import WhisperModel
W=WhisperModel('base.en',device='cpu',compute_type='int8');t=.25;out=[]
for l in LN:
    if not l['say']:   # a silent card: "say":"", "hold": seconds
        d=l.get('hold',1.2);sf.write(f"{D}/vo/{l['id']}_d.wav",np.zeros(int(d*48000)),48000);out.append({**l,'at':round(t,3),'end':round(t+d,3),'words':[]});t+=d;continue
    src=f"{D}/vo/{l['id']}.wav";sem=l.get('pitch',0)
    if l.get('feel'):
        if perform(src,src[:-4]+'_p.wav',l['feel']):src=src[:-4]+'_p.wav'
        else:sem+=FEEL[l['feel']][0]
    s=2**(sem/12);o=f"{D}/vo/{l['id']}_d.wav";sp.run(['ffmpeg','-v','error','-y','-i',src,'-af',f'asetrate={24000*s:.0f},aresample=48000,atempo={1/s:.5f}',o],check=True)
    y,sr=sf.read(o);k=np.where(np.abs(y)>.012)[0];q0=max(0,k[0]-int(.12*sr));q1=q0+int(np.argmax(np.abs(y[q0:k[0]+1])>.003));y=y[max(0,q1-int(.03*sr)):k[-1]+int(.07*sr)]   # a soft first sound (f, th, s, h) is kept
    sf.write(o,y,sr);d=len(y)/sr
    q,_=W.transcribe(o,word_timestamps=True);w=[(z.word.strip(),round(t+z.start,2),round(t+z.end,2)) for g in q for z in g.words]
    if l in OWN:w=script(l['say'],w,t,t+d)
    if l.get('pauses',J.get('pauses'))!='keep' and not l.get('answer') and y.ndim==1:
        z=crisp(y,sr,script(l['say'],w,t,t+d) if w else [],t)
        if len(z)<len(y):
            y=z;sf.write(o,y,sr);d=len(y)/sr;q,_=W.transcribe(o,word_timestamps=True);w=[(z.word.strip(),round(t+z.start,2),round(t+z.end,2)) for g in q for z in g.words]
            if l in OWN:w=script(l['say'],w,t,t+d)
    out.append({**l,'at':round(t,3),'end':round(t+d,3),'words':w});print(f"{l['id']} {t:5.2f}-{t+d:5.2f}  {' '.join(z[0] for z in w)}");t+=d+(l.get('think',3)+l.get('show',.68)-.15 if l.get('answer') else l.get('gap',.18) if l.get('pauses',J.get('pauses'))=='keep' else min(l.get('gap',.18),.2))   # quiz line: thinking time, then the answer
json.dump(out,open(D+'/vo/words.json','w'),indent=1)
