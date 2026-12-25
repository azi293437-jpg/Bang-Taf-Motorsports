import sys; sys.path.insert(0,'code')
import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
from edl import build,wav,MUTE
S,T=build(); SR=48000; N=T*1600; at=lambda i,k=0:[s for s in S if s['id']==i][k]['f0']
rng=np.random.default_rng(1)
# denoised voice sources
import os
def den(n):
    p=f'work/dn_{n}.wav'
    if not os.path.exists(p): subprocess.run(f'ffmpeg -v error -y -i wav/IMG_{n}.wav -af highpass=f=85,afftdn=nr=10:nf=-38:tn=1,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2.5 {p}',shell=True,check=True)
    return sf.read(p,dtype='float32')[0]
vo=np.zeros(N,np.float32); amb=np.zeros(N,np.float32)
for s in S:
    x=den(s['c']); n=s["n"]*1600; a=int(s['a']*SR); y=x[a:a+n].copy(); y=np.pad(y,(0,n-len(y))); k=480; y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); o=s["f0"]*1600
    if s['id'] in MUTE:
        amb[o:o+n]+=y*{'B4':.9,'E':.35,'t3':0,'R':0}.get(s['id'],.3)
    else:
        v=np.sort(np.abs(y))[-int(n*.35):]; g=.17/np.sqrt((v**2).mean()); vo[o:o+n]+=y*np.clip(g,.3,6)
# compressor
e=np.sqrt(sosfilt(butter(1,12,'low',fs=SR,output='sos'),vo**2).clip(1e-9)); g=np.minimum(1,(e/.13)**-.45); vo=vo*g*1.25
# music
inst,_=sf.read('work/inst.wav',dtype='float32'); song,_=sf.read('work/song.wav',dtype='float32')
def rs(x,t0,d): 
    i=np.arange(int(d*SR))/SR*44100+t0*44100; j=i.astype(int).clip(0,len(x)-2); f=(i-j)[:,None]; return x[j]*(1-f)+x[j+1]*f
mus=np.zeros((N,2),np.float32); t=lambda f:f/30
R,L,E=at('R'),at('L2'),at('E')
def put(x,o,fi=.01,fo=.02):
    a=int(fi*SR); b=int(fo*SR); x=x.copy(); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; o=int(o*SR); x=x[:N-o]; mus[o:o+len(x)]+=x
put(rs(inst,36.47-t(R),t(L)+.02),0); put(rs(inst,105.03,t(E)-t(L)+.02),t(L)); put(rs(song,146.2,t(T)-t(E)),t(E),.02,.6)
env=np.zeros(N); 
sp=(np.sqrt(sosfilt(butter(1,8,'low',fs=SR,output='sos'),vo**2).clip(1e-9))>.02).astype(float)
sp=np.convolve(sp[::480],np.ones(45)/45,'same'); sp=np.clip(sp*2.2,0,1); sp=np.interp(np.arange(N)/480,np.arange(len(sp)),sp)
br=.5; mus*=(br*(1-sp)+.115*sp)[:,None]
# sfx
sfx=np.zeros(N,np.float32)
def add(x,f,g):
    o=int(max(0,f/30*SR)); x=x[:N-o]; sfx[o:o+len(x)]+=x*g
def whoosh(d=.42):
    n=int(d*SR); x=rng.standard_normal(n); u=np.linspace(0,1,n); lo=sosfiltfilt(butter(2,[300,1400],'band',fs=SR,output='sos'),x); hi=sosfiltfilt(butter(2,[1500,6000],'band',fs=SR,output='sos'),x); y=(lo*(1-u)+hi*u)*np.sin(np.pi*u)**2; return y/np.abs(y).max()
def popx(f=620):
    n=int(.09*SR); u=np.arange(n)/SR; return np.sin(2*np.pi*(f*u+f*3*u*u))*np.exp(-u*45)
def hit():
    n=int(.9*SR); u=np.arange(n)/SR; y=np.sin(2*np.pi*(48*u+9*(1-np.exp(-u*22))))*np.exp(-u*5.5); c=rng.standard_normal(n)*np.exp(-u*28)*.35; return y+c
def scr():
    n=int(.24*SR); u=np.arange(n)/SR; x=sosfiltfilt(butter(2,[2000,7000],'band',fs=SR,output='sos'),rng.standard_normal(n)); return x/np.abs(x).max()*(.5+.5*np.sin(2*np.pi*22*u)**2)*np.sin(np.pi*u/.24)**.5
def rise(d=1.0):
    n=int(d*SR); u=np.linspace(0,1,n); x=sosfiltfilt(butter(2,[900,8000],'band',fs=SR,output='sos'),rng.standard_normal(n)); return x/np.abs(x).max()*u**3
for i in ['R','i1','n1','k1','p1','f1','t1','w1','C1']: add(whoosh(),at(i)-6,.20)
for f in (R,L,E+51): add(hit(),f,.55)
add(rise(.9),R-27,.12); add(rise(.9),L-27,.10); add(rise(1.2),E+51-36,.10)
add(scr(),at('h4'),.22)
for i,f in [('h3',620),('h4',800),('n2',620),('n4',700),('k2',620),('k4',760),('p2',560),('p3',660),('p4',780),('f3',760),('m1',500),('w3',560),('w4',660),('L1',560)]: add(popx(f),at(i)+(6 if i[0]=='p' else 1),.20)
for i in ('B1','B2','B3','B4'): add(whoosh(.2),at(i)-3,.14)
add(popx(900),at('C1')+76,.2); add(popx(900),E+67,.2)
mix=mus+(vo+amb+sfx)[:,None]; sf.write('work/mix.wav',mix,SR); sf.write('work/vo.wav',vo,SR)
print('vo rms',20*np.log10(np.sqrt((vo[vo.__abs__()>.01]**2).mean())),'peak',np.abs(mix).max())
