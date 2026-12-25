import json,sys,time,torch,numpy as np,soundfile as sf
from voxcpm import VoxCPM
torch.set_num_threads(4);L=json.load(open('lines.json'))
V={'lelaki':'(A Malaysian man in his thirties, friendly energetic salesman, warm confident voice, natural conversational Malay)',
'santai':'(A young Malaysian man, casual relaxed tone, clear natural voice, speaking Malay to a friend)',
'wanita':'(A Malaysian woman in her late twenties, bright friendly clear voice, natural conversational Malay)'}
t=time.time();m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu');sr=m.tts_model.sample_rate;print('load',round(time.time()-t),sr,flush=True)
for k in sys.argv[1].split(','):
    t=time.time();torch.manual_seed(11);np.random.seed(11)
    w=m.generate(text=V[k]+L[2],cfg_value=2.0,inference_timesteps=10);sf.write(f'vox_{k}_2.wav',w,sr);print(k,round(len(w)/sr,1),'s audio',round(time.time()-t),'s',flush=True)
