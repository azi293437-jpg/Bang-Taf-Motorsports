# Procedurally generated, royalty-free uplifting background bed (no samples used).
import numpy as np, wave, sys
SR=48000; BPM=100; beat=60/BPM; dur=float(sys.argv[2])
n=int(SR*dur); L=np.zeros(n); R=np.zeros(n)
rng=np.random.default_rng(7)
def note(f): return 440*2**((f-69)/12)
# progression in D major: D  A  Bm  G  (I V vi IV), 2 bars each... 1 bar = 4 beats
prog=[[62,66,69,74],[61,64,69,73],[62,66,71,74],[62,67,71,74]]
bass=[38,45,47,43]
bar=4*beat
def env(t,a,d):  # attack / exp decay
    return np.minimum(t/a,1)*np.exp(-t/d)
t_all=np.arange(n)/SR
# pad
for b in range(int(dur/bar)+1):
    ch=prog[b%4]; s=int(b*bar*SR); e=min(n,int((b+1)*bar*SR)+int(0.3*SR))
    if s>=n:break
    tt=np.arange(e-s)/SR
    ev=np.minimum(tt/0.6,1)*np.minimum(1,(bar+0.3-tt)/0.5).clip(0)
    for k,m in enumerate(ch):
        f=note(m)
        for det,pan in [(-0.12,0.3),(0.12,0.7)]:
            ff=f*2**(det/12/8)
            w=(np.sin(2*np.pi*ff*tt)+0.25*np.sin(4*np.pi*ff*tt)+0.1*np.sin(6*np.pi*ff*tt))*ev*0.035
            L[s:e]+=w*(1-pan);R[s:e]+=w*pan
    # bass
    f=note(bass[b%4]); 
    for q in range(4):
        qs=s+int(q*beat*SR); qe=min(n,qs+int(beat*SR))
        if qs>=n:break
        tq=np.arange(qe-qs)/SR; w=np.sin(2*np.pi*f*tq)*env(tq,0.01,0.35)*0.16
        L[qs:qe]+=w;R[qs:qe]+=w
# pluck arpeggio (8ths) 
step=beat/2
pat=[0,2,1,3,2,1,3,2]
for i in range(int(dur/step)):
    b=int(i*step/bar); ch=prog[b%4]; m=ch[pat[i%8]]+12
    s=int(i*step*SR); e=min(n,s+int(0.9*SR))
    tt=np.arange(e-s)/SR; f=note(m)
    w=(np.sin(2*np.pi*f*tt)+0.3*np.sin(4*np.pi*f*tt)*np.exp(-tt/0.05))*env(tt,0.003,0.22)*0.05
    pan=0.35 if i%2 else 0.65
    L[s:e]+=w*(1-pan);R[s:e]+=w*pan
# soft kick on 1&3, shaker on 8ths, clap on 2&4 (from bar 2)
for i in range(int(dur/beat)):
    s=int(i*beat*SR)
    if i>=4:
        if i%2==0:
            e=min(n,s+int(0.3*SR)); tt=np.arange(e-s)/SR
            f=50+80*np.exp(-tt/0.03); w=np.sin(2*np.pi*np.cumsum(f)/SR)*env(tt,0.002,0.12)*0.32
            L[s:e]+=w;R[s:e]+=w
        else:
            e=min(n,s+int(0.2*SR)); tt=np.arange(e-s)/SR
            w=rng.standard_normal(e-s)*env(tt,0.001,0.05)*0.05
            L[s:e]+=w*0.9;R[s:e]+=w
    for h in (0,0.5):
        hs=int((i*beat+h*beat)*SR); he=min(n,hs+int(0.06*SR))
        if hs>=n:continue
        tt=np.arange(he-hs)/SR; w=np.diff(rng.standard_normal(he-hs+1))*env(tt,0.002,0.015)*(0.02 if h else 0.012)
        L[hs:he]+=w*0.7;R[hs:he]+=w
# master: fade in/out, soft clip
fade=np.ones(n); fi=int(0.8*SR); fo=int(2.5*SR)
fade[:fi]=np.linspace(0,1,fi); fade[-fo:]=np.linspace(1,0,fo)
st=np.stack([L,R],1)*fade[:,None]
st=np.tanh(st*1.6)/1.6
st/=np.abs(st).max()/0.7
with wave.open(sys.argv[1],'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype(np.int16).tobytes())
