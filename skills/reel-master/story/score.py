"""Original music, effects and voice mix, timed to vo/words.json. score.py <project>. Nothing is sampled from any recording. Transition sounds: sounds.py."""
import os,sys,json,numpy as np,soundfile as sf,soxr
sys.path.insert(0,os.environ['LIB']+'/core/audio');import sfx;from sfx import *;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import sounds as Z
D=sys.argv[1];J=json.load(open(D+'/story.json'));V=json.load(open(D+'/vo/words.json'));SR=sfx.SR;DUR=round((V[-1]['end']+J.get('tail',1.4))*30)/30;N=int(DUR*SR)
rg=np.random.default_rng(sum(map(ord,J['slug']))*7919);bus=lambda:np.zeros((N+SR*4,2));f=lambda m:440*2**((m-69)/12);T=lambda d:np.arange(int(round(d*SR)))/SR
def put(b,x,at,g=1.,pan=0.):
    i=max(0,int(at*SR))
    if i>=len(b):return
    x=np.asarray(x)[:len(b)-i];b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.414;b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.414
dk=lambda d,t:np.exp(-T(d)/t)
def vibe(m,d=2.):t=T(d);w=2*np.pi*f(m);return np.sin(w*t)*np.exp(-t/.8)*(1+.25*np.sin(33*t))*.7+.25*np.sin(4*w*t)*np.exp(-t/.12)
def box(m,d=1.6):t=T(d);w=2*np.pi*f(m);return (np.sin(w*t)*np.exp(-t/.5)+.35*np.sin(3.01*w*t)*np.exp(-t/.16)+.14*np.sin(6.2*w*t)*np.exp(-t/.05))*np.minimum(1,t/.002)
def pluck(m,d=1.1):
    p=int(SR/f(m));b=lp(np.random.default_rng(m).uniform(-1,1,p*4),2400)[:p];b=b-b.mean();o=np.zeros(int(d*SR))
    for i in range(len(o)):o[i]=b[i%p];b[i%p]=.4975*(b[i%p]+b[(i+1)%p])
    return norm(o)*np.minimum(1,np.arange(len(o))/60)
def chip(m,d=.28):t=T(d);return norm(lp(np.sign(np.sin(2*np.pi*f(m)*t)),5000)*np.exp(-t/.1))*.6
def bell(m,d=2.4):t=T(d);w=2*np.pi*f(m);return sum(a*np.sin(r*w*t)*np.exp(-t/q) for r,a,q in((1,.6,1.),(2.76,.3,.5),(5.4,.12,.2)))
def bass(m,d=.7):t=T(d);w=2*np.pi*f(m);return norm((np.sin(w*t)+.5*np.sin(2*w*t)*np.exp(-t/.12)+.25*np.sin(3*w*t)*np.exp(-t/.06))*np.exp(-t/.28)*np.minimum(1,t/.004))
def brass(ms,d=.8):t=T(d);return norm(lp(sum(np.tanh(3*np.sin(2*np.pi*f(m)*t*(1+q*.003)+q)) for m in ms for q in(-1,1)),1700)*np.minimum(1,t/.03)*np.exp(-t/.33))
def pad(ms,d,trem=0):t=T(d);e=np.minimum(1,t/.3)*np.minimum(1,(d-t)/.3);return norm(lp(sum(np.sin(2*np.pi*f(m)*h*t*(1+q*.002)+q*h)/h for m in ms for q in(-1,0,1) for h in range(1,6)),1700)*e*(1-trem*(.5+.5*np.sin(69*t))))
kick=norm(thump(1,52));tom=lambda p=90:norm(thump(1,p));shk=hp(noise(.05),6000)*dk(.05,.012);snap=norm(bp(noise(.06),1500,3500)*dk(.06,.012))
# mood: bpm, root, chords (semitones, one per bar), scale, lead voice, bass steps per bar, drums, pad level, stab at each new line
M={'noir':(112,50,[(0,3,7),(0,3,8),(5,8,12),(7,10,13)],(0,3,5,6,7,10),vibe,(0,3,6,7),'brush',.10),'epic':(92,45,[(0,7,12),(-2,5,10),(-4,3,8),(-2,5,10)],(0,3,5,7,10),pluck,(0,0,7,0),'toms',.16),
   'flirty':(118,53,[(0,4,7),(9,12,16),(5,9,12),(7,11,14)],(0,2,4,7,9),pluck,(0,7,4,7),'pop',.08),'deep':(84,48,[(0,3,7,14),(-4,3,7,12),(-2,5,8,12),(3,7,10,14)],(0,2,3,7,10),bell,(0,None,7,None),'pulse',.20),
   'parlour':(126,55,[(0,4,7),(5,9,12),(7,11,14),(0,4,7)],(0,2,4,5,7,9,11),box,(0,None,None),'none',.09),'arcade':(138,45,[(0,3,7),(-4,0,3),(3,7,10),(-2,2,5)],(0,3,5,7,10),chip,(0,12,0,12),'chip',.05),
   'drive':(124,45,[(0,3,7,10),(-4,3,7,12),(3,7,10,14),(-2,2,5,10)],(0,3,5,7,10),pluck,(0,0,12,0),'house',.09),
   'wonder':(96,60,[(0,4,7),(9,12,16),(5,9,12),(7,11,14)],(0,2,4,7,9),box,(0,None,7,None),'pulse',.14)}
M['low']=(76,45,[(0,3,7,14),(-4,3,7,12)],(0,3,7,10),bell,(0,None,None,None),'none',.22)
M['hope']=(100,48,[(0,4,7,14),(9,12,16),(5,9,12),(7,11,14)],(0,2,4,7,9),box,(0,None,7,None),'pulse',.14)
M['joy']=(126,48,[(0,4,7,11),(7,11,14),(9,12,16),(5,9,12)],(0,2,4,7,9),box,(0,0,12,7),'house',.12)
def old(m,d=1.7):   # worn upright piano heard through a gramophone horn
    t=T(d);w=2*np.pi*f(m)*(1+.0025*np.sin(2*np.pi*1.1*t));q=2*np.pi*np.cumsum(f(m)*(1+.0025*np.sin(2*np.pi*1.1*t)))/SR
    return norm(bp(sum(np.sin(h*q)/h**1.25*np.exp(-t*(1.6+.9*h)) for h in range(1,8)),320,3000)*np.minimum(1,t/.004))
M['gramophone']=(96,45,[(0,3,7),(5,8,12),(7,11,14),(0,3,7)],(0,2,3,5,7,8,11),old,(0,None,None),'crackle',.05)
def use(m):   # a line can carry its own mood; the music changes there and stays until the next one
    global cur,bpm,root,CH,SC,lead,BS,dr,pl,BT,n
    if m not in M:sys.exit(f"unknown mood {m}. Use: {', '.join(M)}")
    cur=m;bpm,root,CH,SC,lead,BS,dr,pl=M[m];root+=J.get('key',0);BT=60/bpm;n=len(BS)
use(V[0].get('mood') or J.get('mood','noir'));mus,fx,vo=bus(),bus(),bus()
spans=[(v['at']-.1 if i else 0,(V[i+1]['at']-.1 if i+1<len(V) else DUR),v) for i,v in enumerate(V)]
lev=lambda t:next((v.get('music',1.) for a,b,v in spans if a<=t<b),1.)
t=0.;k=0;last=root+24;turns=[(a,v['mood']) for a,b,v in spans if v.get('mood')]
mood_at=lambda t:next((m for a,m in reversed(turns) if a<=t+.01),turns[0][1] if turns else cur)
while t<DUR-.15:
    if mood_at(t)!=cur:use(mood_at(t));k=0;last=root+24
    g=lev(t);bar=k//n;ch=CH[bar%len(CH)]
    if g>0:
        if k%n==0:put(mus,pad([root+c for c in ch],BT*n+.3),t,pl*g)
        s=BS[k%n]
        if s is not None:put(mus,bass(root-12+ch[0]+s),t,.5*g)
        if n==3 and k%3:put(mus,pluck(root+ch[k%3]),t,.16*g,-.2)
        for h in(0,.5):
            if rg.random()<(.75 if h==0 else .4):
                pool=[root+12+q+o for o in(0,12) for q in(ch if h==0 else SC)];pool=[p for p in pool if p!=last];last=min(pool,key=lambda p:abs(p-last)+rg.random()*6);put(mus,lead(last),t+h*BT,.13*g,.3-.6*rg.random())
        if dr=='brush':put(mus,shk,t+BT*.62,.05*g,.3);put(mus,snap,t,.10*g*(k%2),-.2)
        if dr=='toms':put(mus,tom(62),t,.5*g*(k%4==0));put(mus,tom(95),t+BT*.5,.28*g*(k%4 in(1,3)),.3);put(mus,tom(80),t,.25*g*(k%4==2),-.3)
        if dr=='pop':put(mus,kick,t,.40*g*(k%2==0));put(mus,snap,t,.22*g*(k%2));put(mus,shk,t+BT/2,.05*g,.3)
        if dr=='pulse':put(mus,kick,t,.28*g*(k%4==0))
        if dr=='house':put(mus,kick,t,.46*g);put(mus,snap,t,.24*g*(k%2));put(mus,shk,t+BT/2,.10*g,.25);put(mus,shk,t+BT*.25,.04*g,-.3);put(mus,shk,t+BT*.75,.04*g,.3);[put(mus,pluck(root+12+ch[(k+q)%len(ch)]),t+q*BT/4,.10*g,.4*(-1)**q) for q in range(4)]
        if dr=='crackle':
            put(mus,lp(hp(noise(BT),900),5200)*.012,t,g)
            for _ in range(5):put(mus,norm(hp(noise(.006),1500)*dk(.006,.0015)),t+rg.random()*BT,.05*rg.random()*g,rg.random()-.5)
            if k%3:[put(mus,old(root+12+c,.5),t,.09*g,.15) for c in ch]
        if dr=='chip':put(mus,kick,t,.35*g*(k%2==0));put(mus,hp(noise(.03),4000)*dk(.03,.008),t+BT/2,.10*g)
    t=min([t+BT]+[a for a,m in turns if m!=cur and a>t+.02]);k+=1
paper=lambda d=.3:norm(bp(noise(d),1200,7000)*np.hanning(int(round(d*SR))))
FX={'hit':lambda t:(put(fx,norm(thump(1,58)),t,.55),put(fx,norm(click(.6)),t,.12)),'whoosh':lambda t:put(fx,whoosh(.35),t-.2,.30),'paper':lambda t:put(fx,paper(.3),t-.05,.18),'pop':lambda t:put(fx,norm(pop()),t,.28),
 'tick':lambda t:put(fx,norm(hp(click(1.1,.6),2200)),t,.14),'clock':lambda t:[put(fx,norm(hp(click(1.1 if i%2 else .9,.6),2200)),t+i*.25,.13) for i in range(6)],'ding':lambda t:put(fx,norm(ding(1)),t,.16),'stab':lambda t:put(mus,brass([root+c for c in CH[0]]+[root+12]),t,.30),
 'sting':lambda t:put(mus,brass([root,root+6,root+9,root+13],1.1),t,.32),'chime':lambda t:[put(fx,bell(root+24+c),t+i*.06,.09,.4-i*.3) for i,c in enumerate(CH[0])],'pen':lambda t:[put(fx,norm(bp(noise(.09),2500,7000)*np.hanning(int(round(.09*SR)))),t+i*.115,.10,.2) for i in range(7)],
 'splash':lambda t:put(fx,norm(lp(noise(1.1),1800)*dk(1.1,.3)),t,.28),'rumble':lambda t:put(fx,norm(lp(noise(1.6),160)*np.hanning(int(round(1.6*SR)))),t,.5),'wind':lambda t:put(fx,norm(lp(brown(2.6),420)*np.hanning(int(round(2.6*SR)))),t,.20),'fire':lambda t:put(fx,norm(bp(noise(1.6),300,3000)*(np.repeat(rg.random(80),int(1.6*SR/80)+1)[:int(round(1.6*SR))]**4)),t,.22),
 'blip':lambda t:put(fx,chip(root+36,.14),t,.18),'power':lambda t:[put(fx,chip(root+24+c,.16),t+i*.07,.16) for i,c in enumerate((0,4,7,12,16))],'buzz':lambda t:put(fx,norm(lp(np.sign(np.sin(2*np.pi*92*T(.4))),900)*np.minimum(1,(.4-T(.4))/.05)),t,.22),'glass':lambda t:put(fx,norm(sum(np.sin(2*np.pi*q*T(.5))*dk(.5,d) for q,d in((3150,.09),(5230,.06),(7410,.04)))),t,.2),'heart':lambda t:(put(fx,norm(thump(1,48)),t,.5),put(fx,norm(thump(1,44)),t+.2,.35))}
FX['riser']=lambda t:put(fx,norm(bp(noise(1.),700,6000)*np.linspace(0,1,SR)**2.4),t-1.,.17)
FX['roll']=lambda t:[put(fx,norm(hp(click(1.4,.6),2600)),t+.9*(i/18)**1.5,.10,.2*(-1)**i) for i in range(19)]   # counter ticking to a stop
FX['coin']=lambda t:[put(fx,norm(sum(np.sin(2*np.pi*q*T(.5))*dk(.5,d) for q,d in((2480,.14),(4170,.1),(6650,.05)))),t+o,.13) for o in(0,.09)]
FX['stamp']=lambda t:(put(fx,norm(thump(1,72)),t,.6),put(fx,norm(lp(noise(.09),2600)*dk(.09,.02)),t,.24))
FX['rip']=lambda t:put(fx,norm(bp(noise(.36),900,8000)*np.linspace(.3,1,int(round(.36*SR)))*(.55+.45*np.sign(np.sin(2*np.pi*46*T(.36))))),t,.17)
FX['down']=lambda t:put(fx,norm(np.sin(2*np.pi*np.cumsum(np.linspace(620,90,int(.55*SR)))/SR)*np.linspace(1,.1,int(.55*SR))),t,.15)
def opening(y):
    """the first word of a line is at least as strong as the rest of it, so its start is never swallowed"""
    a=int(.30*SR);z=np.abs(y)>.012;k=int(np.argmax(z)) if z.any() else 0
    if len(y)<k+2*a:return y
    lo=np.sqrt((y[k:k+a]**2).mean())/max(1e-6,np.sqrt((y[z]**2).mean()))
    if lo>=1.1:return y
    u=min(1.8,1.1/max(lo,.1));g=np.ones(len(y));g[:k+a]=u;e=int(.1*SR);g[k+a:k+a+e]=np.linspace(u,1,len(g[k+a:k+a+e]));y=y*g;return np.where(np.abs(y)>.55,np.sign(y)*(.55+.2*np.tanh((np.abs(y)-.55)/.2)),y)
def under(x,talk=.25,first=.12):
    """voice first: every other sound steps back while someone speaks, most of all under the first word of a line"""
    n=int(.05*SR);h=np.sqrt(np.convolve((vo[:N]**2).max(1)[::48],np.ones(120)/120,'same'));h=np.maximum(h,np.maximum(np.roll(h,-50),np.roll(h,-100)));g=1-(1-talk)*np.clip(np.interp(np.arange(N),np.arange(len(h))*48,h)/.03,0,1)
    for q in V:
        if q['words']:
            a,b=int((q['at']-.06)*SR),int((q['at']+.32)*SR);i=np.arange(max(0,a-n),min(N,b+n));f=np.clip(np.minimum((i-(a-n))/n,((b+n)-i)/n),0,1);g[i]=np.minimum(g[i],1-(1-first)*f)
    return x*g[:,None]
def when(v,w):   # a number is seconds after the line starts; a string is a spoken word; 'end' is the end of the line
    if w=='end':return v['end']
    if isinstance(w,str):return next((q[1] for q in v['words'] if q[0].lower().strip('.,!?:;"') == w),None) or next((q[1] for q in v['words'] if w in q[0].lower()),v['at']+.4)
    return v['at']+w
# sounds that belong to the story (story.json fx): one whoosh at most, the same sound at most twice, never two at once, about one every 2.4 seconds
quiz=any(v.get('answer') for v in V);cues=sorted((max(0,when(v,w)-.02),i,name) for i,v in enumerate(V) for name,w in v.get('fx',[]));keep=[]
for t0,i,name in cues:
    if name!='stab' and name!='sting' and not quiz and (sum(q[2]==name for q in keep)>=(1 if name.startswith('whoosh') else 2) or any(abs(q[0]-t0)<.7 for q in keep) or len(keep)>=max(4,DUR/2.4)):continue
    keep.append((t0,i,name))
# transitions: now and then, each time a different sound (sounds.py). "sounds": 0 in story.json = none, or a number
tr=bus();cuts=json.load(open(D+'/out/cuts.json')) if os.path.exists(D+'/out/cuts.json') else []
air=any(n.startswith('whoosh') for _,_,n in keep);P=Z.plan(cuts,DUR,J['slug'],[q[0] for q in keep],J.get('football',False),J.get('sounds'),(Z.SERIOUS if J.get('photo_reel') or J.get('one_voice') else ())+(('air',) if air else ()))
for name,a in P:x=Z.make(name);put(tr,x,a+.1-Z.S[name][2]*len(x)/SR,Z.LOUD[Z.S[name][0]],.25*(-1)**len(name))
for v in V:
    if turns:use(mood_at(v['at']))
    for t0,i,name in keep:
        if V[i] is v:(FX[name](t0) if name in FX else put(fx,Z.make(name),t0-Z.S[name][2]*len(Z.make(name))/SR,Z.LOUD[Z.S[name][0]]))
    y,sr=sf.read(f"{D}/vo/{v['id']}_d.wav");put(vo,opening(norm(compress(hp(soxr.resample(y,sr,SR),85),.2,3.2),.62))*v.get('vol',1),v['at'])
for v in V:   # quiz lines: a tick for every second of the timer, then a bright answer
    if v.get('answer'):
        z=v['end']-.15;n=int(v.get('think',3))
        for i in range(n):FX['tick'](z+i);FX['tick'](z+i+.5);FX['heart'](z+i) if v.get('last') else None
        FX['chime'](z+n);FX['ding'](z+n);FX['hit'](z+n)
def push(y,amount):
    """"voice_push" in story.json (0-1): softens only the sharpest peaks of the voice, 5 ms ahead of them, so the levelling at the end can leave the words louder"""
    from scipy.ndimage import maximum_filter1d,uniform_filter1d
    a=np.abs(y).max(1);top=a.max();n=int(.005*SR)*2+1;lim=top*(1-.5*amount);g=np.minimum(1,lim/np.maximum(maximum_filter1d(a,n),1e-6));return y*uniform_filter1d(g,n)[:,None]*(top/lim)
if J.get('voice_push'):vo=push(vo,float(J['voice_push']))
m,e,r,v=mus[:N],fx[:N],tr[:N],vo[:N];m=m*(.10/max(1e-6,np.sqrt((m**2).mean())))
def out(name,y):
    y=y.copy();z=int(.08*SR);y[-z:]*=np.linspace(1,0,z)[:,None];sf.write(f'{D}/out/{name}.wav',np.clip(y/max(1,np.abs(y).max()/.92),-1,1),SR)
soft=lambda y:np.where(np.abs(y)>.7,np.sign(y)*(.7+.22*np.tanh((np.abs(y)-.7)/.22)),y)   # rounds off the peaks, so a loud sound never pushes the voice down
def strong():
    """transitions for the version without music: the voice is always clearly the loudest thing; a transition is measured where a phone speaker can play it, and steps back under words. "sound_level" in story.json: 1 = as loud as the voice, .6 is standard"""
    h=int(.08*SR);pk=lambda y:max(1e-6,max(np.sqrt((y[i:i+h]**2).mean()) for i in range(0,max(1,len(y)-h),h//2)));q=hp(v.max(1)*1.25,250);w=[np.sqrt((q[i:i+h]**2).mean()) for i in range(0,len(q)-h,h)];goal=np.percentile([z for z in w if z>.01] or [.1],85)*float(J.get('sound_level',.6));b=bus()
    for name,a in P:
        x=Z.make(name);x=soft(x*min(goal/pk(hp(x,250)),2.6/max(1e-6,np.abs(x).max())));put(b,x,a+.1-Z.S[name][2]*len(x)/SR,1.,.25*(-1)**len(name))
    return under(b[:N],.35)
# two versions: mix = everything; mix_plain = the voice and the transition sounds only (a quiz keeps its timer), so another track can go underneath
os.makedirs(D+'/out',exist_ok=True);out('mix',under(m*.36,.4,.4)+under(e*.45+r*.75)+v*1.25);out('mix_plain',soft(strong()+v*1.25+(under(e*.42) if quiz else 0)))
json.dump([[n,round(float(a),2)] for n,a in P],open(D+'/out/sounds.json','w'));print('TRANSITION SOUNDS',len(P),'on',len(cuts),'cuts:',', '.join(f'{n} {a:.1f}s' for n,a in P))
