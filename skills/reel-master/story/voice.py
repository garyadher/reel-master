"""Directed narration. Each line in story.json has its own say, speed, pitch (semitones), gap (pause after, s) and optional voice. voice.py <project>"""
import json,os,subprocess as sp,sys,numpy as np,soundfile as sf
D=sys.argv[1];LIB=os.environ['LIB'];J=json.load(open(D+'/story.json'));LN=J['lines']
if J.get('quiz'):LN[0]['quiz']=J['quiz']   # the drawing page reads words.json only
for l in LN:
    if l.get('ask'):l['say']=' '.join(l['ask'])   # quiz: the voice always reads the whole question, exactly as shown
os.makedirs(D+'/vo',exist_ok=True);dv=J.get('voice','bm_fable')
json.dump([dict(id=l['id'],text=l.get('speak') or l['say'],voice=l.get('voice',dv),speed=l.get('speed',1.15),lang='en-gb' if l.get('voice',dv)[0]=='b' else 'en-us') for l in LN if l['say']],open(D+'/vo/lines.json','w'))
r=sp.run([sys.executable,LIB+'/core/tts/tts.py',D+'/vo/lines.json',D+'/vo'],capture_output=True,text=True)
if r.returncode:sys.exit(r.stderr[-800:])
from faster_whisper import WhisperModel
W=WhisperModel('base.en',device='cpu',compute_type='int8');t=.25;out=[]
for l in LN:
    if not l['say']:   # a silent card: "say":"", "hold": seconds
        d=l.get('hold',1.2);sf.write(f"{D}/vo/{l['id']}_d.wav",np.zeros(int(d*48000)),48000);out.append({**l,'at':round(t,3),'end':round(t+d,3),'words':[]});t+=d;continue
    s=2**(l.get('pitch',0)/12);o=f"{D}/vo/{l['id']}_d.wav";sp.run(['ffmpeg','-v','error','-y','-i',f"{D}/vo/{l['id']}.wav",'-af',f'asetrate={24000*s:.0f},aresample=48000,atempo={1/s:.5f}',o],check=True)
    y,sr=sf.read(o);k=np.where(np.abs(y)>.012)[0];y=y[max(0,k[0]-int(.03*sr)):k[-1]+int(.07*sr)];sf.write(o,y,sr);d=len(y)/sr
    q,_=W.transcribe(o,word_timestamps=True);w=[(z.word.strip(),round(t+z.start,2),round(t+z.end,2)) for g in q for z in g.words]
    out.append({**l,'at':round(t,3),'end':round(t+d,3),'words':w});print(f"{l['id']} {t:5.2f}-{t+d:5.2f}  {' '.join(z[0] for z in w)}");t+=d+(l.get('think',3)+l.get('show',.68)-.15 if l.get('answer') else l.get('gap',.18))   # quiz line: thinking time, then the answer
json.dump(out,open(D+'/vo/words.json','w'),indent=1)
