# Usage: gen_kw.py lines3.json OUTDIR. Retries each line until its key words are heard; best take is listed in picks.json
import json,subprocess,sys,time,torch,numpy as np,soundfile as sf
from voxcpm import VoxCPM
torch.set_num_threads(4);L=json.load(open(sys.argv[1]));O=sys.argv[2];P={}
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu');sr=m.tts_model.sample_rate
for k,(txt,kw) in L.items():
    best=None
    for seed in(31,43,52):
        t=time.time();torch.manual_seed(seed);np.random.seed(seed)
        w=m.generate(text='(clear articulation, friendly, relaxed, unhurried pace)'+txt,reference_wav_path='vox_lelaki_2.wav',cfg_value=2.0,inference_timesteps=10);f=f'{O}/{k}_{seed}.wav';sf.write(f,w,sr)
        x=subprocess.run(['asr/bin/python','asr.py',f],capture_output=True,text=True).stdout.split('|')[-1].strip()
        y=x.lower().replace('calculator','kalkulator').replace('3','tiga').replace('comment','komen');miss=[q for q in kw if q not in y]
        sec=len(w)/sr;sc=len(miss)+(5 if sec>len(txt)/8 else 0)
        print(k,seed,round(sec,1),'s',round(time.time()-t),'s | kurang',miss,'|',x,flush=True)
        if best is None or sc<best[0]:best=(sc,f'{k}_{seed}')
        if sc==0:break
    P[k]=best[1];json.dump(P,open(f'{O}/picks.json','w'))
