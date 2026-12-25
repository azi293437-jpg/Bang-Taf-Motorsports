# voiceB.py a|b DIR file0 ... file7 (a|b DIR 7 lines, brand1, brand2, offer) -> timing_X.json + voice_X.wav
import json,subprocess,sys,numpy as np,wave
v,V,F=sys.argv[1],sys.argv[2],sys.argv[3:];R=48000
def load(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{V}/{f}.wav','-af','silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,highpass=f=70,loudnorm=I=-17:TP=-2,afade=t=in:d=0.01','-ar',str(R),'-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(b,'<f4')
def onset(x,lo,hi):
    w=int(.03*R);a=int(lo*len(x));q=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same'))[a:int(hi*len(x))]<.02;best=(0,0);n=0
    for k in range(0,len(q),48):
        n=n+1 if q[k] else 0
        if n>best[0]:best=(n,k)
    return (a+best[1])/R,best[0]*48/R
X=[load(f) for f in F];gp=.35;b2=len(X[7])/R+gp;X[7]=np.concatenate([X[7],np.zeros(int(gp*R)),X[8]]);del X[8];d=[len(x)/R for x in X];h,gap=onset(X[2],*((.4,.75) if v=='a' else (.25,.65)))
MIN=[5,4.6,0,7.4,4,5.6,3.4,6,0] if v=='a' else [5.4,4.4,0,5.2,4.4,4.6,3.6,6,0]
LEN=[max(m,x+.45) for m,x in zip(MIN,d)];LEN[2]=max(d[2]+.7,h+2.6);LEN[8]=d[8]+1.2
LEN=[round(round(l*30)/30,4) for l in LEN];T=np.concatenate([[0],np.cumsum(LEN)])
json.dump({'LEN':LEN,'hero':round(h+.12,2),'brand2':round(b2+.12,2),'offer':5.05},open(f'timing_{v}.json','w'))
o=np.zeros(int(R*T[-1]))
for i,x in enumerate(X):
    p=int((T[i]+(.25 if i in(0,8) else .15))*R);o[p:p+len(x)]+=x[:len(o)-p]
print(v,'LEN',LEN,'jumlah',round(T[-1],1),'hero',round(h,2),'jeda',round(gap,2),'suara',[round(z,1) for z in d])
w=wave.open(f'voice_{v}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
