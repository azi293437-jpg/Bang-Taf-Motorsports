import numpy as np, wave, sys
SR=44100; BPM=100; beat=60/BPM; bar=4*beat
DUR=float(sys.argv[1]) if len(sys.argv)>1 else 200
N=int(DUR*SR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def midi(n): return 440*2**((n-69)/12)
def lp(x,a):  # one-pole lowpass
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def lp_fast(x,cut):
    # FFT brickwall-ish lowpass with smooth rolloff
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR)
    X*=1/(1+(f/cut)**4); return np.fft.irfft(X,len(x))
def add(buf,start,sig,pan=0.0,gain=1.0):
    s=int(start*SR); e=min(N,s+len(sig))
    if s>=N: return
    gl=gain*np.sqrt(0.5*(1-pan)); gr=gain*np.sqrt(0.5*(1+pan))
    L[s:e]+=sig[:e-s]*gl; R[s:e]+=sig[:e-s]*gr
def env(n,a,d,s,r,sus_len):
    A=int(a*SR);D=int(d*SR);S=int(sus_len*SR);Rr=int(r*SR)
    return np.concatenate([np.linspace(0,1,A,False),np.linspace(1,s,D,False),np.full(S,s),np.linspace(s,0,Rr)])[:n]
def saw(f,n,det=0):
    t=np.arange(n)/SR; out=0
    for d in ([-det,0,det] if det else [0]):
        ph=(t*f*(1+d))%1.0; out=out+(2*ph-1)
    return out/(3 if det else 1)
# progression (C major key, vi-IV-I-V): Am F C G
prog=[[57,60,64],[53,57,60],[48,52,55,60],[55,59,62]]
bass=[45,41,48,43]
nbars=int(DUR/bar)+1
# PAD
for b in range(nbars):
    ch=prog[b%4]; n=int(bar*SR)+int(0.6*SR)
    sig=sum(saw(midi(m),n,0.004) for m in ch)/len(ch)
    sig=lp_fast(sig,1400)*env(n,0.6,0.3,0.8,0.6,bar-0.9)
    add(L,b*bar,sig,pan=-0.2,gain=0.16); add(L,b*bar,sig,pan=0.2,gain=0.0)
# BASS (8th-note pulse, sine+soft saw)
for b in range(nbars):
    for k in range(8):
        f=midi(bass[b%4]); n=int(beat/2*SR)
        t=np.arange(n)/SR
        sig=np.sin(2*np.pi*f*t)+0.25*lp_fast(saw(f,n),600)
        sig*=np.exp(-t*5)*(1-np.exp(-t*400))
        add(L,b*bar+k*beat/2,sig,gain=0.22 if k%2==0 else 0.15)
# PLUCK ARP (16ths, enters after 4 bars)
arp_pat=[0,1,2,1,2,0,1,2]
for b in range(4,nbars):
    ch=prog[b%4]
    for k in range(16):
        if rng.random()<0.25: continue
        m=ch[arp_pat[k%8]%len(ch)]+12
        n=int(0.35*SR); t=np.arange(n)/SR
        sig=lp_fast(saw(midi(m),n),3000)*np.exp(-t*14)
        add(L,b*bar+k*beat/4,sig,pan=0.35 if k%2 else -0.35,gain=0.06)
# DRUMS
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR
    f=50+90*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)
def hat(open_=False):
    n=int((0.18 if open_ else 0.05)*SR); t=np.arange(n)/SR
    x=rng.standard_normal(n); X=np.fft.rfft(x); fr=np.fft.rfftfreq(n,1/SR); X[fr<7000]=0
    return np.fft.irfft(X,n)*np.exp(-t*(15 if open_ else 70))
def clap():
    n=int(0.25*SR); t=np.arange(n)/SR
    x=rng.standard_normal(n); X=np.fft.rfft(x); fr=np.fft.rfftfreq(n,1/SR); X[(fr<900)|(fr>5000)]=0
    return np.fft.irfft(X,n)*np.exp(-t*18)
K=kick(); 
for b in range(2,nbars):
    for q in range(4):
        add(L,b*bar+q*beat,K,gain=0.33)
        if q in (1,3): add(L,b*bar+q*beat,clap(),gain=0.12)
    for e in range(8):
        add(L,b*bar+e*beat/2+(beat/2 if False else 0),hat(e%2==1 and e==7),pan=0.25,gain=0.05 if e%2 else 0.03)
# master
mix=np.stack([L,R],1) if False else None
# pad/bass were added only via add() which writes to L and R both
st=np.stack([L,R],1)
st/=np.max(np.abs(st))*1.12
fade=int(3*SR); st[-fade:]*=np.linspace(1,0,fade)[:,None]; st[:int(1.5*SR)]*=np.linspace(0,1,int(1.5*SR))[:,None]
out=(st*32767).astype(np.int16)
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
