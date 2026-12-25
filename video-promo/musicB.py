import numpy as np, wave, json, sys
v=sys.argv[1];J=json.load(open(f'timing_{v}.json'));L=J['LEN'];T=np.concatenate([[0],np.cumsum(L)]);H=T[2]+J['hero']
R=44100;D=float(T[-1]);N=int(R*D);out=np.zeros(N+R*3);rng=np.random.default_rng(3)
def add(t,x,g=1):
    i=int(t*R);out[i:i+len(x)]+=x*g if i+len(x)<=len(out) else 0
tt=lambda d:np.arange(int(d*R))/R
f=lambda m:440*2**((m-69)/12)
def pluck(m,d=.5):
    t=tt(d);return (np.sin(2*np.pi*f(m)*t)+.35*np.sin(4*np.pi*f(m)*t)*np.exp(-9*t))*np.exp(-7*t)*np.minimum(1,t/.004)
def pad(ms,d):
    t=tt(d);e=np.minimum(1,t/.25)*np.minimum(1,(d-t)/.25);return sum(np.sin(2*np.pi*f(m)*t+k)+.5*np.sin(2*np.pi*f(m)*1.003*t) for k,m in enumerate(ms))*e/len(ms)
def kick():
    t=tt(.28);return np.sin(2*np.pi*(48*t+9*(1-np.exp(-28*t))))*np.exp(-13*t)
def hat():
    t=tt(.06);n=rng.standard_normal(len(t));return np.diff(n,prepend=0)*np.exp(-70*t)
def clap():
    t=tt(.16);n=rng.standard_normal(len(t));return np.convolve(n,np.ones(4)/4,'same')*np.exp(-26*t)
b,prog=(60/122,[[52,55,59,64],[48,52,55,60],[55,59,62,67],[50,54,57,62]]) if v=='a' else (60/100,[[60,64,67,71],[55,59,62,67],[57,60,64,67],[53,57,60,64]])
n=0;t=0
while t<D-1:
    bar=n//4;c=prog[bar%4];full=t>=H
    if n%4==0:add(t,pad(c,4*b),.10);add(t,pluck(c[0]-24,1.6),.30 if full else .15)
    if full:
        add(t,kick(),.42)
        if n%2:add(t,clap(),.07)
        add(t+b/2,hat(),.035)
    for h in(0,.5):
        if full or h==0:add(t+h*b,pluck(c[(n*2+int(h*2))%4]+12),.085)
    n+=1;t+=b
def blip(m1,m2,d=.13):
    t=tt(d);return np.sin(2*np.pi*(f(m1)*t+(f(m2)-f(m1))*t*t/(2*d)))*np.exp(-24*t)
for x,k in json.load(open(f'sfx_{v}.json')):
    if k=='tap':t=tt(.03);add(x,np.sin(2*np.pi*1800*t)*np.exp(-160*t),.35)
    elif k in('msg','pop'):add(x,blip(*((76,88) if k=='msg' else (72,84))),.2)
# hero: riser then impact
t=tt(1.2);n=np.cumsum(rng.standard_normal(len(t)));n=np.diff(n-np.convolve(n,np.ones(200)/200,'same'),prepend=0);add(H-1.2,n*(t/1.2)**3,.10)
t=tt(1.1);add(H,np.sin(2*np.pi*(42*t+7*(1-np.exp(-20*t))))*np.exp(-4*t),.75)
for m in(72,76,79,84):add(H,pluck(m,1.4),.12);add(T[7]+.05,pluck(m,.5),.05)
o=out[:N];o[-2*R:]*=np.linspace(1,0,2*R);o=np.tanh(o*1.3);o*=.7/abs(o).max()
w=wave.open(f'music_{v}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((o*32767).astype('<i2').tobytes())
