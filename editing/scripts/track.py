# usage: track.py src t0 t1 out.json   detector + bidirectional CSRT tracking
import sys, json, cv2, numpy as np
sys.path.insert(0,sys.path[0]); from frames import read_frames; from platedet import detect
src,t0,t1,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
S=0.5
smalls=[]; dets=[]
for f in read_frames(src,t0,t1):
    smalls.append(cv2.cvtColor(cv2.resize(f,(540,960),interpolation=cv2.INTER_AREA),cv2.COLOR_RGB2BGR))
    dets.append([tuple(float(v) for v in d[:4]) for d in detect(f)])
N=len(smalls)
def near(a,b):
    ca=(a[0]+a[2]/2,a[1]+a[3]/2); cb=(b[0]+b[2]/2,b[1]+b[3]/2)
    return abs(ca[0]-cb[0])<max(a[2],b[2])*0.9 and abs(ca[1]-cb[1])<max(a[3],b[3])*1.8
def mk(g,b):
    t=cv2.TrackerCSRT_create(); t.init(g,tuple(max(1,int(round(v*S))) for v in b)); return t
def run(order):
    res=[None]*N; tr=None; prev=None
    for i in order:
        b=None
        if tr is not None:
            ok,bb=tr.update(smalls[i])
            if ok and bb[2]>2: b=tuple(v/S for v in bb)
        cand=[d for d in dets[i] if (prev is None) or near(d,b or prev)]
        if cand:
            d=max(cand,key=lambda d:d[2]*d[3]); res[i]=('det',d); tr=mk(smalls[i],d); prev=d; continue
        if b is not None: res[i]=('trk',b); prev=b
    return res
fw=run(range(N)); bw=run(range(N-1,-1,-1))
boxes=[]
for i in range(N):
    r=fw[i] if fw[i] and fw[i][0]=='det' else (bw[i] if bw[i] and bw[i][0]=='det' else None)
    extra=[]
    if r is None:
        cands=[x for x in (fw[i],bw[i]) if x]
        if cands: r=('trk',cands[0][1]); extra=[list(c[1]) for c in cands[1:]]
    boxes.append([r[0],*r[1],extra] if r else ['none',0,0,0,0,[]])
json.dump({'src':src,'t0':t0,'t1':t1,'boxes':boxes},open(out,'w'))
from collections import Counter; print(out,N,Counter(b[0] for b in boxes))
