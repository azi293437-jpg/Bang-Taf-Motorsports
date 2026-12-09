"""Per-frame (30fps) VO loudness envelope -> work/env.json, used by the puppet's talk/bob before render."""
import json, os, subprocess, numpy as np
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; SR=24000
T=json.load(open(P+'timing.json')); N=int(T['duration']*SR)+SR; vo=np.zeros(N)
for v in T['vo']:
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',P+v['file'],'-f','f32le','-ac','1','-ar',str(SR),'-']),np.float32)
    o=int(v['start']*SR); vo[o:o+len(x)]+=x[:N-o]
fr=int(T['duration']*30); spf=SR/30
envf=[float(np.sqrt(np.mean(vo[int(i*spf):int((i+1)*spf)]**2)+1e-12)) for i in range(fr)]
mx=max(envf); json.dump([round(min(1,v/(mx*.6)),3) for v in envf],open(P+'work/env.json','w'))
print('env frames',fr)
