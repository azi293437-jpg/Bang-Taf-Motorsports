import numpy as np, wave, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from timeline import T, END_SPEECH
SR=48000
rng=np.random.default_rng(3)
def noise(n): return rng.standard_normal(n)
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def whoosh(d=0.45,up=True):
    n=int(d*SR); t=np.arange(n)/SR; x=noise(n)
    out=np.zeros(n); seg=1024
    for i in range(0,n,seg):
        p=i/n; c=(400+3500*p) if up else (3900-3500*p)
        out[i:i+seg]=bp(x[i:i+seg] if len(x[i:i+seg])==seg else np.pad(x[i:i+seg],(0,seg-len(x[i:i+seg]))),c*0.6,c*1.6)[:len(out[i:i+seg])]
    env=np.sin(np.pi*np.clip(t/d,0,1))**2
    return out*env*0.5
def pop(f=900):
    n=int(0.12*SR); t=np.arange(n)/SR
    fr=f*(1+1.5*np.exp(-t*60)); ph=2*np.pi*np.cumsum(fr)/SR
    return np.sin(ph)*np.exp(-t*38)*0.6
def ding(f=1320):
    n=int(0.9*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.01*t)+0.25*np.sin(2*np.pi*f*3.02*t))*np.exp(-t*5)*(1-np.exp(-t*800))*0.28
def impact():
    n=int(0.9*SR); t=np.arange(n)/SR
    f=38+70*np.exp(-t*12); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.5)
    s+=bp(noise(n),60,2500)*np.exp(-t*14)*0.35
    return s*0.8
def tick():
    n=int(0.02*SR); t=np.arange(n)/SR
    return bp(noise(n),2500,8000)*np.exp(-t*300)*0.25
def shimmer():
    n=int(1.6*SR); t=np.arange(n)/SR; out=np.zeros(n)
    for k,f in enumerate([1568,1976,2349,2637,3136]):
        s=int(k*0.06*SR); tt=t[:n-s]
        out[s:]+=np.sin(2*np.pi*f*tt)*np.exp(-tt*3)*0.12
    return out
dur=float(sys.argv[1]); N=int(dur*SR); L=np.zeros(N)
def add(t,sig,g=1.0):
    s=int(t*SR); e=min(N,s+len(sig))
    if 0<=s<N: L[s:e]+=sig[:e-s]*g
add(0.0,impact(),0.9); add(0.0,whoosh(0.3),0.7); add(0.18,whoosh(0.3),0.7); add(0.3,pop(700),0.6)
add(1.55,pop(1000),0.7); add(2.9,pop(1200),0.4)
ts=T('bayangkan'); add(ts+0.3,whoosh(0.4),0.5)
add(T('kawan')-0.1,pop(800),0.8); add(T('tapi',T('lepas')),pop(600),0.8); add(T('jadi',T('tapi',T('lepas')))+0.45,impact(),0.4); add(T('jadi',T('tapi',T('lepas')))+0.45,pop(1100),0.6)
add(T('dulu',T('sekarang'))-0.1,whoosh(),0.6); add(T('tapi',T('dulu',T('sekarang'))),pop(900),0.6)
add((T('ini',T('sampai',T('dulu',T('sekarang'))))-0.2)-0.05,impact(),0.5); add((T('ini',T('sampai',T('dulu',T('sekarang'))))-0.2)-0.05,ding(),0.8)
for t0 in [T('merekodkan')-0.4, T('dan',T('pada'))]:
    add(t0,whoosh(),0.6)
    for k in range(18): add(t0+0.25+k*0.07,tick(),0.8)
    add(t0+1.55,ding(1568),0.7)
add(T('maknanya'),whoosh(),0.6); add(T('walaupun'),pop(700),0.7)
add(T('tapi',T('walaupun'))+0.15,impact(),0.35); add(T('tapi',T('walaupun'))+0.15,whoosh(0.35,False),0.5)
add(T('terutama')-0.2,whoosh(),0.6)
add(T('tetapi'),whoosh(),0.6); add(T('jarak')-0.1,pop(800),0.7); add(T('bergantung')-0.1,pop(800),0.7)
add(T('jadi',T('awam')),whoosh(),0.6); add(T('jadi',T('awam'))+1.4,ding(1320),0.5)
add(T('kereta',T('jadi',T('awam'))),whoosh(),0.6)
add(T('jadi',T('stesen')),whoosh(),0.6)
for w,a in [('parking',0.3),('pasang',0.2),('kebanyakan',0.1)]: add(T(w,T('stesen'))-a,pop(1000),0.7)
add(T('ev',T('bandar')),ding(1568),0.6)
add(T('tapi',T('ev',T('bandar'))),whoosh(),0.6)
for w,a in [('selalu',0.1),('belum',0.1),('fleksibiliti',0.2)]: add(T(w,T('tapi',T('ev',T('bandar'))))-a,pop(850),0.7)
add(T('better'),ding(1175),0.6)
add(T('kesimpulannya'),impact(),0.5); add(T('kesimpulannya'),whoosh(),0.5)
add(T('dan',T('kesimpulannya'))-0.1,pop(700),0.7); add(T('kemampuan')-0.3,ding(1568),0.6)
add(T('ok',T('kemampuan')),whoosh(),0.6); add(T('komen')-0.2,pop(1000),0.7); add(T('follow')-0.3,pop(1200),0.7)
te=END_SPEECH+0.35; add(te-0.4,whoosh(0.6),0.5); add(te-0.1,shimmer(),1.0)
L=np.clip(L,-1,1)
w=wave.open(sys.argv[2],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((L*0.9*32767).astype(np.int16).tobytes()); w.close()
