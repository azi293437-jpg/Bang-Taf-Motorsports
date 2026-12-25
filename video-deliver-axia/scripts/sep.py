import json,torch,numpy as np,soundfile as sf
from pathlib import Path
from safetensors import safe_open
from demucs.htdemucs import HTDemucs
from fractions import Fraction
from demucs.apply import apply_model
f=safe_open('dm/955717e8.safetensors','pt'); md=f.metadata()
print({k:v[:1500] for k,v in md.items()},flush=True)
kw=json.loads(md.get('kwargs') or md.get('init') or '{}'); 
if isinstance(kw.get('segment'),(str,list)): kw['segment']=Fraction(kw['segment']) if isinstance(kw['segment'],str) else Fraction(*kw['segment'])
kw["segment"]=Fraction(39,5)
m=HTDemucs(**kw); m.load_state_dict({k:f.get_tensor(k).float() for k in f.keys()}); m.eval()
x,sr=sf.read('work/song.wav',dtype='float32'); x=torch.tensor(x.T)
r=x.mean(0); x=(x-r.mean())/r.std()
with torch.no_grad(): o=apply_model(m,x[None],device='cpu',shifts=0,split=True,overlap=.15)[0]
o=o*r.std()+r.mean(); 
v=o[m.sources.index('vocals')]; ins=sum(o[i] for i,s in enumerate(m.sources) if s!='vocals')
sf.write('work/inst.wav',ins.numpy().T,sr); sf.write('work/voc.wav',v.numpy().T,sr); print('sepok')
