import numpy as np, subprocess, json
raw=subprocess.run(["ffmpeg","-v","error","-i","audio16k.wav","-f","s16le","-ac","1","-ar","16000","-"],capture_output=True).stdout
x=np.frombuffer(raw,np.int16).astype(np.float32)/32768
hop=160; n=len(x)//hop
rms=np.sqrt(np.mean(x[:n*hop].reshape(n,hop)**2,1)+1e-12)
db=20*np.log10(rms)
np.save('work/db.npy',db)
floor=np.percentile(db,10); peak=np.percentile(db,95)
thr=floor+0.30*(peak-floor)
print('floor',floor,'peak',peak,'thr',thr)
sp=db>thr
# smooth: fill speech gaps <60ms, remove speech blips <50ms
def runs(m):
    r=[];s=None
    for i,v in enumerate(m):
        if v and s is None: s=i
        if not v and s is not None: r.append((s,i)); s=None
    if s is not None: r.append((s,len(m)))
    return r
sil=[(a/100,b/100) for a,b in runs(~sp) if b-a>=20]
json.dump({'thr':float(thr),'sil':sil},open('work/sil.json','w'))
for a,b in sil: print(f"{a:7.2f}-{b:7.2f} ({b-a:.2f})")
