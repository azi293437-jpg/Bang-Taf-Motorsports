import json,subprocess,time,torch,numpy as np,soundfile as sf
from voxcpm import VoxCPM
torch.set_num_threads(4);L=json.load(open('lines2.json'))
K={0:['pernah','kena','tanya','gaji','boleh','kereta apa','kelam','kira'],5:['pening','pilih','saga','s70','sebelah-sebelah','beza','259','ringgit','sebulan'],7:['berkenan','buat','sebut harga','pdf','terus','hantar','wa'],8:['ada','tiga','pilih','suka','siap nama','gambar','sendiri'],4:['suka saga','tekan','depos','10','sembilan tahun','547','ringgit']}
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False,device='cpu');sr=m.tts_model.sample_rate
A={'9 tahun':'sembilan tahun','3':'tiga','deposit':'depos','deposito':'depos','posi':'depos','pozi':'depos'}
for i in(0,5,7,8,4):
    for seed in(31,32,33):
        t=time.time();torch.manual_seed(seed);np.random.seed(seed)
        w=m.generate(text='(clear articulation, friendly, relaxed, unhurried pace)'+L[i],reference_wav_path='vox_lelaki_2.wav',cfg_value=2.0,inference_timesteps=10);f=f's2/{i}_{seed}.wav';sf.write(f,w,sr)
        x=subprocess.run(['asr/bin/python','asr.py',f],capture_output=True,text=True).stdout.split('|')[-1].strip();y=x.lower()
        if '9 tahun' in y:y+=' sembilan tahun'
        if '3' in y:y+=' tiga'
        if 'posi' in y or 'pozi' in y:y+=' depos'
        miss=[k for k in K[i] if k not in y];print(i,seed,round(len(w)/sr,1),'s',round(time.time()-t),'s | kurang',miss,'|',x,flush=True)
        if not miss:break
