# Usage: voice.py DIR idx:file[:tempo] ...  Trims each line, sets LEN/CAP2/message times in stage.html, writes voice.wav
import re,subprocess,numpy as np,wave,sys
R=48000;V=sys.argv[1];X=[]
for a in sys.argv[2:]:
    f,k=(a.split(':')+['1'])[:2]
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{V}/{f}.wav','-af',f'silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,atempo={k},highpass=f=70,loudnorm=I=-17:TP=-2,afade=t=in:d=0.01','-ar',str(R),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    X.append(np.frombuffer(b,'<f4'))
gp=.35;b2=len(X[9])/R+gp;X[9]=np.concatenate([X[9],np.zeros(int(gp*R)),X[10]]);del X[10]  # brand lines share a scene
d=[len(x)/R for x in X]
def pause(x,lo,hi):  # middle of the quietest 0.12 s between fractions lo..hi
    w=int(.12*R);e=np.convolve(x*x,np.ones(w)/w,'same');a,b=int(lo*len(x)),int(hi*len(x));return (a+int(np.argmin(e[a:b])))/R
def onset(x,lo,hi):  # end of the longest quiet stretch between fractions lo..hi
    w=int(.03*R);a=int(lo*len(x));q=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same'))[a:int(hi*len(x))]<.02
    best=(0,0);n=0
    for k in range(0,len(q),48):
        n=n+1 if q[k] else 0
        if n>best[0]:best=(n,k)
    return (a+best[1])/R
p2,p6=onset(X[2],.6,.9),pause(X[6],.3,.65);mid=onset(X[2],.2,.5);r=lambda v:round(v*30)/30
LEN=[d[0]+.5,max(4.2,d[1]+.45),max(d[2]+.7,p2+2.8),max(9.3,d[3]+.4),max(5.6,d[4]+.4),max(6.4,d[5]+.4),max(5,d[6]+.5),max(6.7,d[7]+.4),6.2,max(3.5,d[8]+.4-6.2),max(6,d[9]+.45),d[10]+1.2]
LEN=[round(r(v),4) for v in LEN];T=np.concatenate([[0],np.cumsum(LEN)])
s=open('stage.html').read()
s=re.sub(r'const MID=[\d.]+','const MID=%.2f'%(mid+.1),s,count=1);s=re.sub(r'const LEN=\[[^\]]+\]','const LEN='+str(LEN),s,count=1)
s=re.sub(r"2:\[[\d.]+,",f"2:[{p2+.15:.2f},",s,count=1);s=re.sub(r"6:\[[\d.]+,",f"6:[{p6+.15:.2f},",s,count=1)
s,n=re.subn(r"10:\[[\d.]+,",f"10:[{b2+.12:.2f},",s);assert n==1
for t,m in[(LEN[0]*.5,'1,.Kejap'),(LEN[0]*.78,'1,.Sikit'),(T[1]+.4,'0,.Takpe')]: s,n=re.subn(r"\[[\d.]+,(?="+m+")",f"[{t:.2f},",s);assert n==1,m
s,n=re.subn(r'const OFF=[\d.]+','const OFF=5.05',s);assert n==1  # RM99 is spoken 4.85 s into 9n_31
open('stage.html','w').write(s)
o=np.zeros(int(R*T[-1]));S=[0,1,2,3,4,5,6,7,8,10,11]
for i,x in enumerate(X):
    a=T[S[i]]+(.25 if i in(0,10) else .15);p=int(a*R);o[p:p+len(x)]+=x[:len(o)-p];print(i,f'{a:.2f}-{a+d[i]:.2f}')
print('LEN',LEN,'jumlah',T[-1],'mid',round(mid,2),'hero',round(p2,2),'depan',round(p6,2))
w=wave.open('voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
