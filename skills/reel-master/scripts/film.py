#!/usr/bin/env python3
"""film.py: a few seconds of real, freely licensed film inside a reel (old silent films, newsreels, space, nature).
find "frankenstein 1910" [--before 1931]     search Archive.org and Wikimedia Commons, open licences only
scenes <project> <id> [from] [to]            pictures with times, to choose a moment -> out/film-scenes.jpg
cut <project> <name> <id|file> <start> <seconds>   take that moment into the project and note its credit in story.json
<id> is what find prints: ia:... or wm:...  A file on this computer works too: cut <project> goal my.mov 12.5 2 --credit "Filmed by me"
Only the seconds you ask for are fetched, never the whole film, and never its sound. See references/film.md"""
import datetime,html,json,re,shutil,subprocess as sp,sys,urllib.parse as up,urllib.request as ur,concurrent.futures as cf
from pathlib import Path
UA='reel-film/1.0 (local video tool)'
def get(u,q=None):
    try:return json.load(ur.urlopen(ur.Request(u+('?'+up.urlencode(q,True) if q else ''),headers={'User-Agent':UA}),timeout=25))
    except Exception as e:return {'error':str(e)}
def licence(s):
    """short name of an open licence, or None. Non-commercial and no-derivatives ones are refused: a cut-up clip is a derivative"""
    s=(s or '').lower().replace('_','-')
    if re.search(r'\bnc\b|\bnd\b|-nc|-nd|noncommercial|noderiv',s):return None
    if re.search(r'publicdomain/zero|\bcc0\b',s):return 'CC0'
    if re.search(r'publicdomain|public domain|\bpd\b|^pd-',s):return 'Public domain'
    m=re.search(r'(?:licenses/|cc[ -])(by-sa|by)[/ -]?([\d.]+)?',s);return f"CC {m[1].upper()} {m[2] or ''}".strip() if m else None
text=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',' '.join(s) if isinstance(s,list) else str(s or '')))).strip()
def ia(i):
    j=get('https://archive.org/metadata/'+up.quote(i));m=j.get('metadata')
    if not m:sys.exit(f"Archive.org did not answer for {i}: {j.get('error','no such film')}")
    F=[f for f in j['files'] if re.search(r'\.(mp4|m4v|ogv|webm)$',f['name'],re.I) and int(f.get('height') or 0)>=240]
    if not F:sys.exit(f'{i} has no playable video file')
    F.sort(key=lambda f:(not f['name'].lower().endswith(('.mp4','.m4v')),abs(min(int(f['height']),1080)-1080),int(f.get('size') or 0)))   # the sharpest up to 1080 lines
    f=F[0];n=str(f.get('length') or 0);sec=sum(float(q)*60**k for k,q in enumerate(reversed(n.split(':'))))
    return dict(url=f'https://archive.org/download/{up.quote(i)}/{up.quote(f["name"])}',seconds=sec,title=text(m.get('title')),by=text(m.get('creator')) or '',year=str(m.get('year') or m.get('date') or '')[:4],licence=licence(m.get('licenseurl')),page='https://archive.org/details/'+i)
def wm_item(p):
    v=(p.get('videoinfo') or [{}])[0];e=v.get('extmetadata',{});g=lambda k:text(e.get(k,{}).get('value'))
    D=[d for d in v.get('derivatives',[]) if 360<=int(d.get('height') or 0)<=1080 and 'video' in d.get('type','')];D.sort(key=lambda d:-int(d['height']))
    y=re.search(r'\b(1[89]\d\d|20\d\d)\b',g('DateTimeOriginal'));return dict(url=(D[0]['src'] if D else v.get('url')),seconds=float(v.get('duration') or 0),title=text(p.get('title','')).removeprefix('File:'),by=g('Artist')[:80],year=y[1] if y else '',licence=licence(g('LicenseShortName') or g('License')),page=v.get('descriptionurl',''))
WQ={'action':'query','format':'json','prop':'videoinfo','viprop':'url|size|mime|extmetadata|derivatives'};WU='https://commons.wikimedia.org/w/api.php'
def source(i):
    if i.startswith('ia:'):return ia(i[3:])
    if i.startswith('wm:'):
        j=get(WU,{**WQ,'titles':'File:'+i[3:]});P=list(j.get('query',{}).get('pages',{}).values())
        if not P or 'videoinfo' not in P[0]:sys.exit(f'Wikimedia Commons did not answer for {i}: {text(j.get("error","no such file"))[:160]}')
        return wm_item(P[0])
    p=Path(i).expanduser().resolve()
    if not p.is_file():sys.exit(f'{i}: use an id from find (ia:... or wm:...) or a video file on this computer')
    d=sp.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(p)],capture_output=True,text=True).stdout
    return dict(url=str(p),seconds=float(d or 0),title=p.stem,by='',year='',licence='own file',page='')
def old(y):return y.isdigit() and int(y)<=datetime.date.today().year-96   # United States: films published 95 full years ago are free
def find(q,before=None):
    words=' AND '.join(re.findall(r"[\w']+",q));y=f' AND year:[1880 TO {int(before)-1}]' if before else ''
    with cf.ThreadPoolExecutor(2) as ex:
        a=ex.submit(get,'https://archive.org/advancedsearch.php',{'q':f'({words}) AND mediatype:movies AND licenseurl:*creativecommons*{y}','fl[]':['identifier','title','year','licenseurl','downloads'],'sort[]':'downloads desc','rows':25,'output':'json'})
        b=ex.submit(get,WU,{**WQ,'generator':'search','gsrnamespace':6,'gsrsearch':'filetype:video '+q,'gsrlimit':15});a,b=a.result(),b.result()
    n=0
    for d in a.get('response',{}).get('docs',[]):
        l=licence(d.get('licenseurl'))
        if l:n+=1;print(f"ia:{d['identifier']}\n    {text(d.get('title'))[:80]}  {d.get('year','year?')}  {l}")
    for p in b.get('query',{}).get('pages',{}).values():
        v=wm_item(p)
        if v['licence'] and (not before or (v['year'] and int(v['year'])<int(before))):n+=1;print(f"wm:{v['title']}\n    {v['year'] or 'year?'}  {v['seconds']:.0f}s  {v['licence']}  {v['by'][:40]}")
    for w,j in(('Archive.org',a),('Wikimedia Commons',b)):
        if 'error' in j:print(f"note: {w} did not answer ({text(j['error']['info'] if isinstance(j['error'],dict) else j['error'])[:90]}). Try again in a minute.")
    if not n:print('nothing with an open licence. Try fewer words.')
    print('On Archive.org the uploader chooses the licence, and it can be wrong. Trust it only for films you can date (see references/film.md).')
def ff(v):return ['-user_agent',UA] if v['url'].startswith('http') else []
def scenes(D,i,a=None,b=None):
    v=source(i);a=float(a or 0);b=min(float(b or v['seconds']),v['seconds'] or 1e9)
    if b<=a:sys.exit(f"the film is {v['seconds']:.0f} seconds long")
    T=[round(a+(b-a)*(k+.5)/24,1) for k in range(24)];q=D/'out/film-scenes';shutil.rmtree(q,ignore_errors=True);q.mkdir(parents=True)
    def one(k):sp.run(['ffmpeg','-v','error','-y',*ff(v),'-ss',str(T[k]),'-i',v['url'],'-frames:v','1','-vf','scale=320:240:force_original_aspect_ratio=decrease,pad=320:240:-1:-1','-q:v','3',str(q/f'{k:02}.jpg')],capture_output=True,timeout=90)
    with cf.ThreadPoolExecutor(4) as ex:list(ex.map(one,range(24)))   # four at a time: these are free public services
    P=sorted(q.glob('*.jpg'))
    if not P:sys.exit('could not read the film')
    sp.run(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-i','-','-vf',f'tile=6x{-(-len(P)//6)}:padding=6','-frames:v','1',str(D/'out/film-scenes.jpg')],input=b''.join(p.read_bytes() for p in P),check=True)
    print(f"{v['title']} {v['year']}, {v['licence']}, {v['seconds']:.0f}s\nleft to right, top to bottom: "+' '.join(f'{T[int(p.stem)]}' for p in P)+f"\n{D/'out/film-scenes.jpg'}");shutil.rmtree(q)
def cut(D,name,i,start,secs,credit=None):
    if not re.fullmatch(r'[a-z][a-z0-9_]*',name):sys.exit('name: small letters and digits, like creature')
    start,secs=float(start),float(secs)
    if not .4<=secs<=8:sys.exit('take 0.4 to 8 seconds')
    v=source(i)
    if not v['licence']:sys.exit(f"STOP: {v['title']} has no open licence that allows cutting it. Choose another.")
    if v['seconds'] and start+secs>v['seconds']+.1:sys.exit(f"the film ends at {v['seconds']:.1f}s")
    q=D/'film'/name;tmp=D/'film'/(name+'.tmp');shutil.rmtree(tmp,ignore_errors=True);tmp.mkdir(parents=True);s=tmp/'s.mp4'
    r=sp.run(['ffmpeg','-v','error','-y',*ff(v),'-ss',str(start),'-i',v['url'],'-t',str(secs),'-an','-vf','fps=30','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',str(s)],capture_output=True,text=True,timeout=240)
    if r.returncode or not s.exists():shutil.rmtree(tmp);sys.exit('could not take that moment: '+r.stderr[-300:])
    c=re.findall(r'crop=(\d+):(\d+):(\d+):(\d+)',sp.run(['ffmpeg','-hide_banner','-i',str(s),'-vf','cropdetect=limit=28:round=2:reset=0','-f','null','-'],capture_output=True,text=True).stderr)
    w,h=map(int,sp.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0:s=x',str(s)],capture_output=True,text=True).stdout.strip().split('x'))
    crop=f'crop={":".join(c[-1])},' if c and int(c[-1][0])>w*.6 and int(c[-1][1])>h*.6 else ''   # black borders off, unless the scene itself is dark
    sp.run(['ffmpeg','-v','error','-y','-i',str(s),'-vf',crop+"scale='min(1440,iw)':-2",'-q:v','3',str(tmp/'%04d.jpg')],check=True);s.unlink();n=len(list(tmp.glob('*.jpg')))
    if n<8:shutil.rmtree(tmp);sys.exit('that moment has almost no pictures')
    shutil.rmtree(q,ignore_errors=True);tmp.rename(q)
    p=D/'story.json';J=json.load(open(p));f={'frames':n,'from':start,'title':v['title'],'year':v['year'],'by':v['by'],'licence':v['licence'],'page':v['page']}
    if credit:f['by']=credit
    J.setdefault('film',{})[name]=f;json.dump(J,open(p,'w'),indent=1,ensure_ascii=False)
    print(f"film('{name}',t-a) is ready: {n/30:.1f}s, {f['licence']}, {v['title']} {v['year']}")
    if v['licence'].startswith('CC BY'):print(f"Credit needed in the caption: {f['by'] or v['title']} ({v['licence']})")
    if v['page'].startswith('https://archive.org') and not old(v['year']):print('CHECK: the date does not prove this film is free. Make sure who owns it before you post.')
if __name__=='__main__':
    a=sys.argv[1:];opt={}
    for k in('--before','--credit'):
        if k in a:i=a.index(k);opt[k]=a[i+1];del a[i:i+2]
    try:
        if a[0]=='find':find(' '.join(a[1:]),opt.get('--before'))
        elif a[0]=='scenes':scenes(Path(a[1]).expanduser().resolve(),*a[2:5])
        elif a[0]=='cut':cut(Path(a[1]).expanduser().resolve(),*a[2:6],opt.get('--credit'))
        else:sys.exit(__doc__)
    except (IndexError,TypeError):sys.exit(__doc__)
