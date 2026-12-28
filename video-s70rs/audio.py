import sys, numpy as np, wave, subprocess
from pathlib import Path
from scipy.signal import butter, sosfilt
from scipy import ndimage as nd
B=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(B/'code')); import edit as E
SR=48000; N=int(E.END*SR); r=np.random.default_rng(5); T=lambda d:np.arange(int(d*SR))/SR
def dec(f): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-ac','2','-ar',str(SR),'-f','f32le','-']),np.float32).reshape(-1,2).astype(float)
def bp(x,a,b): return sosfilt(butter(2,[a,b],'bp',fs=SR,output='sos'),x)
fx=np.zeros(N)
def add(t,x,g):
    i=max(0,int(t*SR)); x=x[:N-i]; fx[i:i+len(x)]+=g*x
w=T(.34); whoosh=bp(r.normal(size=len(w)),500,5000)*np.sin(np.pi*w/.34)**3; whoosh/=abs(whoosh).max()
i_=T(.9); imp=np.sin(2*np.pi*(42*i_+6*(1-np.exp(-i_*16))))*np.exp(-i_*5.5); cl=bp(r.normal(size=len(i_)),800,6000)*np.exp(-i_*45); imp=imp+.35*cl/abs(cl).max()
p=T(.05); tick=np.sin(2*np.pi*(1500-9000*p)*p)*np.exp(-p*90)
rs=T(1.5); q=rs/1.5; ris=bp(r.normal(size=len(rs)),1500,9000)*q**3; ris/=abs(ris).max(); ris+=.4*np.sin(2*np.pi*np.cumsum(200+900*q**2)/SR)*q**3
for s,n in zip(E.SH,E.ST):
    if s[7]=='whip': add(n/30-.17,whoosh,.34)
    if s[7]=='flash': add(n/30-.2,whoosh,.26); add(n/30,imp,.30)
for b in E.BIG: add(b,imp,.30)
for a,b,_,ls in E.TX:
    for l in ls:
        for x in l:
            if x[1]>0: add(x[1]-.02,tick,.10)
add(22.46-1.5,ris,.30); add(36.88-1.2,ris[:int(1.2*SR)]*0+ris[int(.3*SR):],.18); add(41.04,imp,.45); add(39.98,imp,.2)
for k in (41.2,41.35): add(k,tick,.5)
vo=dec(B/'vo/a.wav').mean(1); v=np.zeros(N); v[:min(N,len(vo))]=vo[:N]
v=sosfilt(butter(2,85,'hp',fs=SR,output='sos'),v); v+=.18*bp(v,2500,6500); v*=.8/abs(v).max(); v=np.tanh(1.25*v)/np.tanh(1.25)*.85
m=dec(B/'work/music.mp3')
def on(t):                                            # hentakan sebenar dekat t
    s0=m.mean(1)[int((t-.25)*SR):int((t+.25)*SR)]; e=nd.uniform_filter1d(abs(s0),240); d=np.maximum(0,e[480:]-e[:-480]); return t-.25+(int(d.argmax())+240)/SR
D=on(8.0); F=on(40.0); print('drop',round(D,3),'hit akhir',round(F,3)); X=int(.012*SR)
mm=np.zeros((N,2))
for t0,t1,s in ((0,2.46,D-2.46),(2.46,18.46,D),(18.46,22.46,D+24),(22.46,38.46,D),(38.46,40.75,D+28),(41.04,E.END,F)):
    i=int(t0*SR); n=min(int((t1-t0)*SR)+X,N-i); j=int(s*SR); seg=m[j:j+n].copy()
    if len(seg)<n: seg=np.vstack([seg,np.zeros((n-len(seg),2))])
    if i: seg[:X//3]*=np.linspace(0,1,X//3)[:,None]
    seg[-X:]*=np.linspace(1,0,X)[:,None]; mm[i:i+n]+=seg
g=np.ones(N)
for t0,t1,k in ((0,2.46,2.2),(18.46,22.46,1.6),(38.46,40.75,1.6)): g[int(t0*SR):int(t1*SR)]=k
mm*=nd.uniform_filter1d(g,480)[:,None]; mm/=np.sqrt((mm**2).mean())
env=np.minimum(1,nd.maximum_filter1d(abs(v),SR//8)*5); env=nd.uniform_filter1d(env,SR//7)
bed=mm*.062*(1-.55*env)[:,None]
fd=np.ones(N); k=int(.5*SR); fd[-k:]=np.linspace(1,0,k)
out=(v[:,None]+bed+(fx*.5*(1-.45*env))[:,None])*fd[:,None]; out=np.tanh(out*.95); out*=.9/abs(out).max()
for nm,x in(('mix',out),('vosfx',np.repeat(((v+fx*.5*(1-.45*env))*fd)[:,None],2,1))):
    x=x*.9/max(.9,abs(x).max())
    with wave.open(str(B/f'work/{nm}.wav'),'wb') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((x*32767).astype('<i2').tobytes())
