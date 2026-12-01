# Original, royalty-free background bed synthesized from scratch.
import numpy as np, wave, sys
SR=48000; BPM=104; beat=60/BPM; DUR=float(sys.argv[2]) if len(sys.argv)>2 else 70
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def note(f): return 440*2**((f-69)/12)
def add(sig,t0,pan=0.5,buf=None):
    i=int(t0*SR); j=min(N,i+len(sig))
    if i>=N: return
    L[i:j]+=sig[:j-i]*(1-pan); R[i:j]+=sig[:j-i]*pan
def env(n,a,d,s,r,sl):
    t=np.arange(n)/SR; e=np.ones(n)*s
    A=int(a*SR); D=int(d*SR); Rr=int(r*SR)
    e[:A]=np.linspace(0,1,A); e[A:A+D]=np.linspace(1,s,len(e[A:A+D]))
    e[-Rr:]*=np.linspace(1,0,Rr); return e
prog=[[60,64,67,72],[55,59,62,67],[57,60,64,69],[53,57,60,65]]  # C G Am F
bass=[36,43,45,41]
bar=4*beat; nbars=int(DUR/bar)+1
for b in range(nbars):
    ch=prog[b%4]; t0=b*bar
    # pad
    n=int(bar*SR*1.05); t=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*note(m)*t+0.3*np.sin(2*np.pi*0.3*t))*0.5+0.25*np.sin(2*np.pi*note(m)*1.003*t) for m in ch)
    add(pad*env(n,0.6,0.5,0.8,0.6,0)*0.035,t0)
    # bass
    for k in range(4):
        n=int(beat*SR*0.95); t=np.arange(n)/SR
        s=np.sin(2*np.pi*note(bass[b%4])*t)+0.3*np.sin(4*np.pi*note(bass[b%4])*t)
        add(s*env(n,0.01,0.2,0.5,0.1,0)*0.09,t0+k*beat)
    # pluck arpeggio (8ths)
    for k in range(8):
        m=ch[[0,1,2,3,2,1,2,3][k]]+12
        n=int(0.5*SR); t=np.arange(n)/SR
        s=(np.sin(2*np.pi*note(m)*t)+0.4*np.sin(4*np.pi*note(m)*t))*np.exp(-t*9)
        add(s*0.05,t0+k*beat/2,pan=0.35 if k%2 else 0.65)
    # drums (start after bar 1)
    if b>=1:
        for k in range(4):
            if k in (0,2):
                n=int(0.3*SR); t=np.arange(n)/SR
                f=50+80*np.exp(-t*30); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12)
                add(s*0.22,t0+k*beat)
            if k in (1,3):
                n=int(0.2*SR); t=np.arange(n)/SR
                s=rng.standard_normal(n)*np.exp(-t*25)*0.05+np.sin(2*np.pi*190*t)*np.exp(-t*30)*0.06
                add(s,t0+k*beat)
        for k in range(8):
            n=int(0.05*SR); t=np.arange(n)/SR
            s=np.diff(rng.standard_normal(n+1))*np.exp(-t*90)*0.018
            add(s,t0+k*beat/2,pan=0.6)
# fade in/out
fi=int(1.0*SR); fo=int(2.5*SR)
for ch in (L,R): ch[:fi]*=np.linspace(0,1,fi); ch[-fo:]*=np.linspace(1,0,fo)
st=np.stack([L,R],1); st/=np.abs(st).max()/0.8
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
