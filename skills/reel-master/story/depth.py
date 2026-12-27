#!/usr/bin/env python3
"""Depth in ordinary photos, so the camera can move inside a still picture.
depth.py install              download the small free model once (99 MB, Depth Anything V2 Small, Apache 2.0), checked against its fingerprint
depth.py map <photo> <out.png> a grey picture: white is near, black is far
Without the model everything still works; photos just move as flat pictures."""
import hashlib,os,subprocess as sp,sys
from pathlib import Path
MODEL=Path(os.environ.get('REEL_DEPTH') or Path.home()/'.cache/reel-depth/depth-v2-small.onnx')
URL='https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/4472b7362082ad9968fee890ca0f1e5aca36b93d/onnx/model.onnx';SHA='afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c'
def install():
    if MODEL.exists():return print('already there:',MODEL)
    MODEL.parent.mkdir(parents=True,exist_ok=True);t=MODEL.with_suffix('.part');sp.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','-o',str(t),URL],check=True)
    if hashlib.sha256(t.read_bytes()).hexdigest()!=SHA:t.unlink();sys.exit('The download does not match its fingerprint, so it was thrown away. Try again.')
    t.replace(MODEL);print('saved',MODEL)
def maps(pairs):
    import numpy as np,onnxruntime as ort;from PIL import Image;from scipy import ndimage as nd
    s=ort.InferenceSession(str(MODEL),providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
    for src,out in pairs:
        im=Image.open(src).convert('RGB');k=518/min(im.size);w,h=[max(14,round(v*k/14)*14) for v in im.size]
        a=(np.asarray(im.resize((w,h),Image.BICUBIC),np.float32)/255-[.485,.456,.406])/[.229,.224,.225]
        d=s.run(None,{n:a.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze();p,q=np.percentile(d,[1,99]);d=np.clip((d-p)/max(1e-6,q-p),0,1)
        d=nd.gaussian_filter(nd.grey_dilation(d,size=(7,7)),2.2)   # near things keep a small margin, so their outline does not tear
        Image.fromarray((d*255).round().astype('uint8')).save(out)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['install']:install()
    elif a[:1]==['map'] and len(a)>=3 and len(a)%2:maps(list(zip(a[1::2],a[2::2])))
    else:sys.exit(__doc__)
