import json,sys,time,torch,numpy as np,soundfile as sf
from voxcpm import VoxCPM
torch.set_num_threads(4);L=json.load(open('lines.json'))
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu');sr=m.tts_model.sample_rate
for a in sys.argv[1].split(','):
    i,seed=map(int,a.split(':'));t=time.time();torch.manual_seed(seed);np.random.seed(seed)
    w=m.generate(text='(clear articulation, friendly, confident, unhurried pace)'+L[i],reference_wav_path='vox_lelaki_2.wav',cfg_value=2.0,inference_timesteps=14);sf.write(f'v_{i}_{seed}.wav',w,sr);print(i,seed,round(len(w)/sr,1),'s audio',round(time.time()-t),'s',flush=True)
