# voice4.py n0_43 n1_52 ... off  -> voice4.wav + t4.json (scene times follow the spoken words)
import sys,json,re,subprocess,numpy as np,soundfile as sf
V='../voice/';fs=[f'{V}s7/{a}.wav' for a in sys.argv[1:]];assert len(fs)==9
try:W=json.load(open('words4.json'))
except Exception:W={}
need=[f for f in fs if f not in W]
if need:
    for l in subprocess.run([V+'asr/bin/python',V+'words.py',*need],capture_output=True,text=True).stdout.splitlines():
        p=l.split();f=next(x for x in need if l.startswith(x));W[f]=[[re.sub(r'\W','',w.rsplit('@',1)[0]).lower(),float(w.rsplit('@',1)[1])] for w in p if '@' in w]
    json.dump(W,open('words4.json','w'))
SR=48000;X=[];LEAD=[]
for f in fs:
    x,sr=sf.read(f);x=x if x.ndim==1 else x[:,0];n=int(len(x)*SR/sr);x=np.interp(np.arange(n)*sr/SR,np.arange(len(x)),x)
    e=np.where(abs(x)>.012)[0];a=max(0,e[0]-int(.03*SR));z=min(len(x),e[-1]+int(.12*SR));x=x[a:z]
    v=x[abs(x)>.02];x=x*(.11/np.sqrt((v**2).mean()));X.append(np.clip(x,-.95,.95));LEAD.append(a/SR)
L=[len(x)/SR for x in X]
def at(i,*ks,last=False):
    h=[t for w,t in W[fs[i]] if any(k in w for k in ks)]
    if not h:sys.exit(f'word {ks} not in {fs[i]}: {W[fs[i]]}')
    return max(0,(h[-1] if last else h[0])-LEAD[i])
P=[];m={};T=[0]*12
def put(i,t,a=0,b=None):
    x=X[i][int(a*SR):int((b or 99)*SR)].copy();k=int(.012*SR);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);P.append((t,x));return t+len(x)/SR
s=.2;e=put(0,s);m['b1']=s+at(0,'ambil')-.1;m['b2']=s+at(0,'lama')+.05
T[1]=e+.05;s=T[1]+.3;e=put(1,s);T[2]=max(T[1]+1.9,s+at(1,'siap')-.35)
T[3]=max(T[2]+2.1,e-.1);s=T[3]+.45;c=at(2,'terus')-.05;e=put(2,s,0,c);m['tap1']=s+at(2,'depos','deposit')+.15;m['tap2']=m['tap1']+.42
T[4]=m['tap2']+.45;s=T[4]+.35;e=put(2,s,c);m['rm']=s+at(2,'547','lima')-c-.05
T[5]=e+.35;s=T[5]+.2;e=put(3,s);m['sal']=s+at(3,'masuk')-.1;m['fit']=s+at(3,'ikut')-.05
T[6]=e+.3;s=T[6]+.2;e=put(4,s);m['beza']=max(T[6]+1.7,s+at(4,'terus')+.1);m['btn']=max(m['beza']+.7,e-.2)
s=max(e+.35,m['btn']+.1);e=put(5,s);m['tapb']=max(m['btn']+.75,s+at(5,'tekan')+.15);T[7]=max(m['tapb']+.3,s+at(5,'jadi')-.35);T[8]=max(T[7]+2.2,s+at(5,'hantar')-.6)
T[9]=max(T[8]+2.3,e+.2);s=T[9]+.4;e=put(6,s);T[10]=max(T[9]+2.4,s+at(6,'bukan','brand')-.2)
m['all']=max(T[10]+2.7,e+.35);e=put(7,m['all']+.45);T[11]=max(m['all']+2.1,e-.25)
s=T[11]+.75;e=put(8,s);off=s+at(8,'99','sembilan',last=True)+0;m['kom']=s+at(8,'komen','comment')-.05
dur=round(e+2.3,2);out=np.zeros(int(dur*SR))
for t,x in P:i=int(t*SR);out[i:i+len(x)]+=x
sf.write('voice4.wav',out,SR,subtype='PCM_16')
json.dump({'T':[round(t,2) for t in T],'off':round(off,2),'dur':dur,'m':{k:round(v,2) for k,v in m.items()}},open('t4.json','w'));print(open('t4.json').read())
