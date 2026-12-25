import numpy as np,json,soundfile as sf
J=json.load(open('t4.json'));T=J['T'];M=J['m'];D=J['dur'];R=48000;N=int(R*D);out=np.zeros((N+R*4,2));rng=np.random.default_rng(4);b=60/112
def add(t,x,g=1,pan=0):
    i=int(max(0,t)*R)
    if x.ndim==1:x=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.41
    x=x[:len(out)-i];out[i:i+len(x)]+=x*g
tt=lambda d:np.arange(int(d*R))/R
f=lambda m:440*2**((m-69)/12)
def pluck(m,d=.6):t=tt(d);return(np.sin(2*np.pi*f(m)*t)+.3*np.sin(4*np.pi*f(m)*t)*np.exp(-9*t))*np.exp(-6*t)*np.minimum(1,t/.005)
def pad(ms,d):t=tt(d);e=np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4);return sum(np.sin(2*np.pi*f(m)*t+k)+.5*np.sin(2*np.pi*f(m)*1.004*t) for k,m in enumerate(ms))*e/len(ms)
def kick():t=tt(.26);return np.sin(2*np.pi*(47*t+8*(1-np.exp(-28*t))))*np.exp(-13*t)
def hat():t=tt(.05);return np.diff(rng.standard_normal(len(t)),prepend=0)*np.exp(-80*t)
def clap():t=tt(.15);return np.convolve(rng.standard_normal(len(t)),np.ones(4)/4,'same')*np.exp(-28*t)
def air(d,peak=.45,lo=6,hi=60):  # soft whoosh: noise through a moving smoother, swells and dies
    t=tt(d);n=rng.standard_normal(len(t));c=np.cumsum(n);g=lambda k:np.concatenate([np.zeros(k),(c[k:]-c[:-k])/k])
    p=t/d;w=np.clip(1-abs(p-peak)/max(peak,1-peak),0,1);x=(g(lo)*w+g(hi)*(1-w)*2);x-=np.convolve(x,np.ones(400)/400,'same');e=np.where(p<peak,(p/peak)**2,((1-p)/(1-peak))**2);x*=e;pn=np.linspace(-.6,.6,len(t))
    return np.stack([x*np.sqrt((1-pn)/2),x*np.sqrt((1+pn)/2)],1)*1.4
prog=[[53,57,60,64],[55,59,62,67],[52,55,59,64],[57,60,64,67]];H=M['rm'];n=0;t=0;G0=T[1]+1.0;hold=lambda t:M['all']-.1<=t<T[11]+.9
while t<D-1.2:
    bar=n//4;c=prog[bar%4];lv=0 if t<G0 or hold(t) else 1 if t<H else 2
    if n%4==0:add(t,pad(c,4*b+.2),.12);add(t,pluck(c[0]-12,1.8),.13 if lv<2 else .2)
    if lv:
        add(t,kick(),.3 if lv==1 else .4)
        if n%2 and lv==2:add(t,clap(),.07,.1)
        add(t+b/2,hat(),.03,-.25)
    for h in(0,.5,.75)if lv==2 else(0,.5):
        add(t+h*b,pluck(c[(n+int(h*4))%4]+12),.075,(-.4,.4)[(n+int(h*4))%2])
    n+=1;t+=b
def blip(a,z,d=.13):t=tt(d);return np.sin(2*np.pi*(f(a)*t+(f(z)-f(a))*t*t/(2*d)))*np.exp(-24*t)
def tick(fr=1800):t=tt(.03);return np.sin(2*np.pi*fr*t)*np.exp(-160*t)
def thud():t=tt(.22);return np.sin(2*np.pi*(70*t+3*(1-np.exp(-30*t))))*np.exp(-18*t)
kinds=set()
for x,k in json.load(open('sfx4.json')):
    kinds.add(k)
    if k=='msg':add(x,blip(76,88),.2)
    elif k=='pop':add(x,blip(72,84,.1),.16)
    elif k=='tap':add(x,tick(),.4);add(x+.03,thud(),.12)
    elif k=='key':add(x,tick(2600),.16)
    elif k in('lift','send'):add(x,air(.95),.30 if k=='lift' else .36)
    elif k=='land':add(x,thud(),.3)
    elif k=='paper':add(x,air(.5,.25,3,20),.32)
    elif k=='fan':[add(x+i*.09,air(.28,.3,3,14),.26) for i in range(3)]
    elif k=='gather':add(x,air(1.6,.8,5,50),.42);add(x+1.3,thud(),.4);[add(x+1.3,pluck(m,1.2),.07) for m in(72,76,79)]
    elif k=='ding':[add(x+i*.06,pluck(m,1),.10) for i,m in enumerate((84,88,91))]
    elif k=='hero':add(x-1,air(1.05,.93,4,40),.3);add(x,thud(),.5);[add(x,pluck(m,1.4),.1) for m in(72,76,79,84)]
    else:print('no sound for',k)
o=out[:N];o[-int(1.8*R):]*=np.linspace(1,0,int(1.8*R))[:,None];o=np.tanh(o*1.25);o*=.7/abs(o).max();sf.write('music4.wav',o,R,subtype='PCM_16');print(sorted(kinds))
