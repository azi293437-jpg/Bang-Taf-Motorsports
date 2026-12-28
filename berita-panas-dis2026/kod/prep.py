import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
import sys; S=sys.argv[1]
im=Image.open(S+'/a/sheet_src.png').convert('RGBA'); A=np.array(im)
names=['thumbs','smug','think','shock','laugh','point','car','check','stress','shrug','idea','yes']
al=A[...,3]>40
lab,n=nd.label(nd.binary_dilation(al,iterations=1)); H,W=al.shape
com=[(s[0].start+s[0].stop)/2 for s in nd.find_objects(lab)]
# anchor bodies = 12 largest comps; small comps -> nearest body by bbox distance within same row
objs=nd.find_objects(lab); size=nd.sum(al,lab,range(1,n+1))
big=sorted(np.argsort(-size)[:12],key=lambda i:(round(com[i]/330-0.5),objs[i][1].start))
own={i:k for k,i in enumerate(big)}
for i in range(n):
    if i in own or size[i]<12: continue
    s=objs[i]; best=None
    for k,b in enumerate(big):
        o=objs[b]; dx=max(o[1].start-s[1].stop,s[1].start-o[1].stop,0); dy=max(o[0].start-s[0].stop,s[0].start-o[0].stop,0)
        d=dx+3*dy
        if best is None or d<best[0]: best=(d,k)
    own[i]=best[1]
    if s[0].start<170 and 715<(s[1].start+s[1].stop)/2<865: own[i]=2
for k,name in enumerate(names):
    m=np.isin(lab,[i+1 for i,v in own.items() if v==k]); ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    c=A[y0:y1,x0:x1].copy(); c[~m[y0:y1,x0:x1]]=0
    o=Image.fromarray(c); o=o.resize((o.width*2,o.height*2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
    pad=24; cv=Image.new('RGBA',(o.width+2*pad,o.height+pad)); cv.paste(o,(pad,pad),o)
    a=np.array(cv).astype(float); s=a[...,3]>110; s=nd.binary_fill_holes(nd.binary_closing(np.pad(s,30),iterations=8))[30:-30,30:-30]
    d=nd.distance_transform_edt(~s); ring=np.clip(13-d,0,1)
    fa=a[...,3:]/255; out=a[...,:3]*fa+255*(1-fa); 
    res=np.dstack([out,ring*255]).clip(0,255).astype(np.uint8); Image.fromarray(res).save(f'{S}/film/st/{name}.png')
fs=[Image.open(f'{S}/film/st/{n}.png') for n in names]; Wt=Image.new('RGB',(1600,1080),(247,197,21))
for i,f in enumerate(fs):
    f=f.copy(); f.thumbnail((390,350)); Wt.paste(f,(i%4*400,i//4*360),f)
Wt.save(S+'/a/st2.png')
# SFX (disintesis, 48k mono)
import wave; R=48000; rng=np.random.default_rng(3)
def sv(n,x,g=.9):
    x=x/np.abs(x).max()*g; w=wave.open(f'{S}/film/sfx/{n}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
T=lambda d:np.arange(int(R*d))/R
from scipy.signal import butter,sosfilt
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
t=T(.35); sv('whoosh',bp(rng.normal(size=t.size),500,5000)*np.sin(np.pi*t/.35)**2)
t=T(.12); sv('pop',np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t*32))
t=T(.7); sv('boom',np.sin(2*np.pi*(46*t+14*(1-np.exp(-t*22))))*np.exp(-t*6)+.25*bp(rng.normal(size=t.size),200,3000)*np.exp(-t*40))
t=T(.9); sv('ding',sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in((1318,1,5),(2637,.4,8),(3951,.15,12))))
t=T(.45); sv('buzz',np.sign(np.sin(2*np.pi*155*t))*.5*((t%.24)<.17)+np.sin(2*np.pi*155*t)*((t%.24)<.17))
t=T(.09); sv('tick',bp(rng.normal(size=t.size),1800,7000)*np.exp(-t*70))
t=T(.9); f=np.where(t<.22,392,np.where(t<.44,370,np.where(t<.62,349,330-30*(t-.62)))); sv('wah',np.tanh(3*np.sin(2*np.pi*np.cumsum(f)/R+.4*np.sin(2*np.pi*6*t)))*np.minimum(1,(.9-t)*5)*(.6+.4*np.sin(2*np.pi*4.5*t)))
t=T(1.0); sv('riser',bp(rng.normal(size=t.size),600,7000)*(t**2.5))
t=T(.9); sv('cash',sum(np.sin(2*np.pi*f*t)*np.exp(-t*7) for f in(2093,2637,3136))+np.roll(sum(np.sin(2*np.pi*f*t)*np.exp(-t*7) for f in(2349,3136,3520)),3000))
